from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models import (
    DemandRecord, InventoryBalance, Material, Organization, OrganizationMembership,
    PurchaseOrder, PurchaseOrderLine, Shipment, Supplier, User, Warehouse, ExceptionRecord, ExceptionEvidence,
)
from app.core.auth import hash_password


def seed_demo(db: Session) -> None:
    existing_org = db.scalar(select(Organization).where(Organization.slug == "demo-manufacturing"))
    if existing_org:
        _seed_dashboard_records(db, existing_org, datetime.now(timezone.utc))
        return
    now = datetime.now(timezone.utc)
    org = Organization(name="Demo Manufacturing Co.", slug="demo-manufacturing")
    user = User(identity_provider_subject="demo-admin", email="admin@example.test", display_name="Demo Admin", password_hash=hash_password("DemoPassword!123"))
    db.add_all([org, user]); db.flush()
    db.add(OrganizationMembership(organization_id=org.id, user_id=user.id, role="admin"))
    supplier = Supplier(organization_id=org.id, external_ref="SUP-001", name="Northstar Metals", approved=True)
    material = Material(organization_id=org.id, sku="RM-AL-6061", name="Aluminium billet", base_unit="kg", criticality="critical")
    warehouse = Warehouse(organization_id=org.id, code="WH-01", name="Main Plant Warehouse", location={"region": "demo"})
    db.add_all([supplier, material, warehouse]); db.flush()
    po = PurchaseOrder(organization_id=org.id, external_ref="PO-10042", supplier_id=supplier.id, ordered_at=now - timedelta(days=10), expected_at=now + timedelta(days=2))
    db.add(po); db.flush()
    db.add(PurchaseOrderLine(organization_id=org.id, purchase_order_id=po.id, material_id=material.id, ordered_quantity=Decimal("1000"), unit="kg", received_quantity=Decimal("0"), expected_at=po.expected_at))
    db.add(Shipment(organization_id=org.id, external_ref="SHP-9001", purchase_order_id=po.id, supplier_id=supplier.id, carrier_name="Demo Freight", status="delayed", planned_eta=now + timedelta(days=2), current_eta=now + timedelta(days=9), source_classification="synthetic"))
    db.add(InventoryBalance(organization_id=org.id, material_id=material.id, warehouse_id=warehouse.id, on_hand_quantity=Decimal("250"), reserved_quantity=Decimal("40"), blocked_quantity=Decimal("10"), safety_stock_quantity=Decimal("50"), unit="kg", as_of=now))
    db.add(DemandRecord(organization_id=org.id, material_id=material.id, warehouse_id=warehouse.id, period_start=(now - timedelta(days=30)).date(), period_end=now.date(), quantity=Decimal("900"), unit="kg", basis="plan"))
    db.commit()

    # Deterministic 15-record manufacturing scenario for dashboard development.
    # These are explicitly synthetic records, not claims about a live carrier feed.
    _seed_dashboard_records(db, org, now)


def _seed_dashboard_records(db: Session, org: Organization, now: datetime) -> None:
    existing = {row.exception_ref for row in db.scalars(select(ExceptionRecord).where(ExceptionRecord.organization_id == org.id)).all()}
    if len(existing) >= 15:
        return
    suppliers = db.scalars(select(Supplier).where(Supplier.organization_id == org.id)).all()
    materials = db.scalars(select(Material).where(Material.organization_id == org.id)).all()
    warehouses = db.scalars(select(Warehouse).where(Warehouse.organization_id == org.id)).all()
    for index in range(1, 16):
        ref = f"DEMO-EX-{index:03d}"
        if ref in existing:
            continue
        supplier = suppliers[(index - 1) % len(suppliers)]
        material = materials[(index - 1) % len(materials)]
        warehouse = warehouses[(index - 1) % len(warehouses)]
        if len(suppliers) < 5 and index > len(suppliers):
            supplier = Supplier(organization_id=org.id, external_ref=f"SUP-{index:03d}", name=f"{['Atlas','Beacon','Cobalt','Delta','Everest'][index % 5]} Industrial Supply", approved=index % 4 != 0, status="active")
            db.add(supplier); db.flush(); suppliers.append(supplier)
        if len(materials) < 5 and index > len(materials):
            material = Material(organization_id=org.id, sku=f"RM-{index:03d}", name=f"{['Aluminium billet','Copper coil','Polymer resin','Steel fastener','Silicon wafer'][index % 5]} {index:03d}", base_unit="kg", criticality="critical" if index % 3 == 0 else "standard")
            db.add(material); db.flush(); materials.append(material)
        if len(warehouses) < 3 and index > len(warehouses):
            warehouse = Warehouse(organization_id=org.id, code=f"WH-{index:02d}", name=f"Plant {index:02d} Warehouse", location={"region": "synthetic"})
            db.add(warehouse); db.flush(); warehouses.append(warehouse)
        po = PurchaseOrder(organization_id=org.id, external_ref=f"PO-DEMO-{index:04d}", supplier_id=supplier.id, ordered_at=now - timedelta(days=index + 3), expected_at=now + timedelta(days=(index % 8) + 1))
        db.add(po); db.flush()
        db.add(PurchaseOrderLine(organization_id=org.id, purchase_order_id=po.id, material_id=material.id, ordered_quantity=Decimal(500 + index * 25), unit=material.base_unit, received_quantity=Decimal(0), expected_at=po.expected_at))
        shipment = Shipment(organization_id=org.id, external_ref=f"SHP-DEMO-{index:04d}", purchase_order_id=po.id, supplier_id=supplier.id, carrier_name=f"Carrier {chr(65 + (index % 5))}", status="delayed" if index % 3 == 0 else "in_transit", planned_eta=now + timedelta(days=2), current_eta=now + timedelta(days=2 + (index % 7)), source_classification="synthetic")
        db.add(shipment); db.flush()
        db.add(InventoryBalance(organization_id=org.id, material_id=material.id, warehouse_id=warehouse.id, on_hand_quantity=Decimal(100 + index * 12), reserved_quantity=Decimal(index * 2), blocked_quantity=Decimal(index % 4), safety_stock_quantity=Decimal(20), unit=material.base_unit, as_of=now))
        db.add(DemandRecord(organization_id=org.id, material_id=material.id, warehouse_id=warehouse.id, period_start=(now - timedelta(days=30)).date(), period_end=now.date(), quantity=Decimal(300 + index * 15), unit=material.base_unit, basis="synthetic-plan"))
        exception = ExceptionRecord(organization_id=org.id, exception_ref=ref, exception_type="shipment_delay" if index % 3 == 0 else "supplier_risk", title=f"{material.name} supply exception {index:03d}", description=f"Shipment {shipment.external_ref} for {material.name} requires operational review.", severity=["low", "medium", "high", "critical"][index % 4], status="NEW", primary_entity_type="shipment", primary_entity_id=shipment.id)
        db.add(exception); db.flush()
        db.add(ExceptionEvidence(organization_id=org.id, exception_id=exception.id, evidence_type="shipment", source_entity_type="shipment", source_entity_id=shipment.id, source_system="synthetic-demo", source_record_ref=shipment.external_ref, observed_at=now, content_summary=f"Synthetic operational record for {supplier.name} and {material.name}.", classification="fact"))
    db.commit()
