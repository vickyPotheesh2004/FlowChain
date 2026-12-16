from datetime import datetime, timezone
import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.workflow import build_investigation_graph
from app.domain.models import ExceptionEvidence, ExceptionRecord, ImpactCalculation, Investigation, InvestigationFinding, Recommendation, Shipment, PurchaseOrderLine
from app.services.impact import calculate_impact
from app.services.recovery import plan_recovery, production_exposure
from app.services.repositories import get_demand_for_material, get_inventory_for_material, get_production_requirements, get_shipment, get_supplier


def run_investigation(db: Session, organization_id: uuid.UUID, exception_id: uuid.UUID, trace_id: str) -> Investigation:
    exception = db.scalar(select(ExceptionRecord).where(ExceptionRecord.id == exception_id, ExceptionRecord.organization_id == organization_id))
    if not exception:
        raise LookupError("Exception not found")
    evidence_rows = db.scalars(select(ExceptionEvidence).where(ExceptionEvidence.exception_id == exception_id, ExceptionEvidence.organization_id == organization_id)).all()
    evidence = [{"id": str(row.id), "summary": row.content_summary, "classification": row.classification, "source": row.source_record_ref} for row in evidence_rows]
    shipment = get_shipment(db, organization_id, exception.primary_entity_id) if exception.primary_entity_type == "shipment" and exception.primary_entity_id else None
    supplier = get_supplier(db, organization_id, uuid.UUID(shipment["supplier_id"])) if shipment and shipment.get("supplier_id") else None
    material_id = None
    if shipment and shipment.get("purchase_order_id"):
        line = db.scalar(select(PurchaseOrderLine).where(PurchaseOrderLine.purchase_order_id == uuid.UUID(shipment["purchase_order_id"]), PurchaseOrderLine.organization_id == organization_id))
        material_id = line.material_id if line else None
    inventory = get_inventory_for_material(db, organization_id, material_id) if material_id else []
    demand = get_demand_for_material(db, organization_id, material_id) if material_id else []
    production = get_production_requirements(db, organization_id, material_id) if material_id else []
    unknowns: list[str] = []
    calculations: list[dict] = []
    recommendations: list[dict] = []
    delay_days = 0
    if shipment and shipment.get("planned_eta") and shipment.get("current_eta"):
        planned = datetime.fromisoformat(shipment["planned_eta"])
        current = datetime.fromisoformat(shipment["current_eta"])
        delay_days = max(0, (current - planned).days)
    if inventory:
        balance = inventory[0]
        demand_quantity = Decimal(demand[0]["quantity"]) if demand else None
        demand_days = ((datetime.fromisoformat(demand[0]["period_end"]) - datetime.fromisoformat(demand[0]["period_start"])).days or 1) if demand else None
        impact = calculate_impact(on_hand=Decimal(balance["on_hand"]), reserved=Decimal(balance["reserved"]), blocked=Decimal(balance["blocked"]), safety_stock=Decimal(balance["safety_stock"]), demand_quantity=demand_quantity, demand_days=demand_days, expected_delay_days=delay_days)
        calculations.append({"name": "inventory_impact", "statement": f"Projected shortage is {impact.projected_shortage_units} {balance['unit']}", "evidence_refs": [balance["id"]], "inputs": {"inventory_balance_id": balance["id"], "delay_days": delay_days}, "result": {"usable_inventory": str(impact.usable_inventory), "coverage_days": str(impact.coverage_days) if impact.coverage_days is not None else None, "projected_shortage_units": str(impact.projected_shortage_units)}, "formula_version": impact.formula_version, "warnings": impact.warnings})
        if production:
            exposure = production_exposure(required_units=sum((Decimal(p["required_quantity"]) for p in production), Decimal("0")), usable_units=impact.usable_inventory)
            calculations.append({"name": "production_exposure", "statement": f"Production exposure is {'present' if exposure['exposed'] else 'not present'}", "evidence_refs": [p["production_order_id"] for p in production], "inputs": {"production_orders": [p["production_order_id"] for p in production], "usable_inventory": str(impact.usable_inventory)}, "result": exposure, "formula_version": "production-exposure-v1", "warnings": []})
        recommendations = plan_recovery(coverage_days=impact.coverage_days, delay_days=delay_days, has_approved_alternate=False, transferable_units=Decimal("0"), production_exposed=bool(production))
    else:
        unknowns.append("Inventory balance unavailable")
    if not shipment: unknowns.append("Shipment record unavailable")
    if not supplier: unknowns.append("Supplier record unavailable")
    state = {"trace_id": trace_id, "organization_id": str(organization_id), "exception_id": str(exception_id), "evidence": evidence, "calculations": calculations, "unknowns": sorted(set(unknowns)), "recommendations": recommendations, "supplier_context": supplier or {}, "logistics_context": shipment or {}, "inventory_context": inventory[0] if inventory else {}}
    result = build_investigation_graph().invoke(state)
    now = datetime.now(timezone.utc)
    investigation = Investigation(organization_id=organization_id, exception_id=exception_id, workflow_status=result.get("status", "failed"), workflow_version="investigation-v1", trace_id=trace_id, summary="Bounded evidence-first investigation completed", started_at=now, completed_at=now)
    db.add(investigation); db.flush()
    for finding in result.get("findings", []):
        db.add(InvestigationFinding(organization_id=organization_id, investigation_id=investigation.id, finding_type=finding.get("classification", "unknown"), statement=finding.get("statement", ""), classification=finding.get("classification", "unknown"), evidence_refs=finding.get("evidence_refs", [])))
    for calculation in calculations:
        db.add(ImpactCalculation(organization_id=organization_id, investigation_id=investigation.id, calculation_name=calculation["name"], formula_version=calculation["formula_version"], inputs=calculation["inputs"], result=calculation["result"], warnings=calculation["warnings"]))
    for option in result.get("recommendations", []):
        action_type = option.get("action_type", "needs_information")
        db.add(Recommendation(organization_id=organization_id, exception_id=exception_id, investigation_id=investigation.id, action_type=action_type, title=option.get("title", "Additional information required"), description=option.get("expected_benefit", option.get("reason", "Operational constraints are not verified")), constraints_checked={"feasibility": option.get("feasibility", "UNVERIFIED")}, assumptions={"items": option.get("assumptions", [])}, risks={"items": option.get("risks", [])}, estimated_cost=option.get("estimated_cost"), status="proposed", action_payload={"action_type": action_type, "exception_id": str(exception_id)}))
    db.commit(); db.refresh(investigation)
    return investigation
