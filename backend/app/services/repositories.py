"""Small tenant-scoped repository functions used by workflows and MCP.

These functions deliberately return plain dictionaries so the agent and integration
boundaries cannot accidentally leak SQLAlchemy sessions or cross-tenant rows.
"""
from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models import (
    DemandRecord, InventoryBalance, Material, ProductionOrder, ProductionOrderMaterial,
    Shipment, Supplier, SupplyChainEvent,
)


def get_supplier(db: Session, organization_id: uuid.UUID, supplier_id: uuid.UUID) -> dict | None:
    row = db.scalar(select(Supplier).where(Supplier.id == supplier_id, Supplier.organization_id == organization_id))
    return None if row is None else {"id": str(row.id), "name": row.name, "external_ref": row.external_ref, "approved": row.approved, "status": row.status}


def get_shipment(db: Session, organization_id: uuid.UUID, shipment_id: uuid.UUID) -> dict | None:
    row = db.scalar(select(Shipment).where(Shipment.id == shipment_id, Shipment.organization_id == organization_id))
    if row is None:
        return None
    events = db.scalars(select(SupplyChainEvent).where(SupplyChainEvent.entity_id == row.id, SupplyChainEvent.organization_id == organization_id).order_by(SupplyChainEvent.occurred_at)).all()
    return {"id": str(row.id), "external_ref": row.external_ref, "purchase_order_id": str(row.purchase_order_id) if row.purchase_order_id else None, "supplier_id": str(row.supplier_id) if row.supplier_id else None, "status": row.status, "planned_eta": row.planned_eta.isoformat() if row.planned_eta else None, "current_eta": row.current_eta.isoformat() if row.current_eta else None, "events": [{"id": str(e.id), "event_type": e.event_type, "occurred_at": e.occurred_at.isoformat(), "payload": e.payload} for e in events]}


def get_inventory_for_material(db: Session, organization_id: uuid.UUID, material_id: uuid.UUID) -> list[dict]:
    rows = db.scalars(select(InventoryBalance).where(InventoryBalance.material_id == material_id, InventoryBalance.organization_id == organization_id)).all()
    return [{"id": str(r.id), "material_id": str(r.material_id), "warehouse_id": str(r.warehouse_id), "on_hand": str(r.on_hand_quantity), "reserved": str(r.reserved_quantity), "blocked": str(r.blocked_quantity), "safety_stock": str(r.safety_stock_quantity), "unit": r.unit, "as_of": r.as_of.isoformat()} for r in rows]


def get_material(db: Session, organization_id: uuid.UUID, material_id: uuid.UUID) -> dict | None:
    row = db.scalar(select(Material).where(Material.id == material_id, Material.organization_id == organization_id))
    return None if row is None else {"id": str(row.id), "sku": row.sku, "name": row.name, "unit": row.base_unit, "criticality": row.criticality}


def get_demand_for_material(db: Session, organization_id: uuid.UUID, material_id: uuid.UUID) -> list[dict]:
    rows = db.scalars(select(DemandRecord).where(DemandRecord.material_id == material_id, DemandRecord.organization_id == organization_id)).all()
    return [{"id": str(r.id), "quantity": str(r.quantity), "unit": r.unit, "period_start": r.period_start.isoformat(), "period_end": r.period_end.isoformat(), "warehouse_id": str(r.warehouse_id) if r.warehouse_id else None} for r in rows]


def get_production_requirements(db: Session, organization_id: uuid.UUID, material_id: uuid.UUID) -> list[dict]:
    rows = db.execute(select(ProductionOrderMaterial, ProductionOrder).join(ProductionOrder, ProductionOrder.id == ProductionOrderMaterial.production_order_id).where(ProductionOrderMaterial.material_id == material_id, ProductionOrderMaterial.organization_id == organization_id, ProductionOrder.organization_id == organization_id)).all()
    return [{"production_order_id": str(r.ProductionOrderMaterial.production_order_id), "external_ref": r.ProductionOrder.external_ref, "required_quantity": str(r.ProductionOrderMaterial.required_quantity), "unit": r.ProductionOrderMaterial.unit, "required_by": r.ProductionOrderMaterial.required_by.isoformat(), "priority": r.ProductionOrder.priority, "status": r.ProductionOrder.status} for r in rows]
