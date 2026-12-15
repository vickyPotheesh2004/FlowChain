from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models import (
    DemandRecord, InventoryBalance, Material, Organization, OrganizationMembership,
    PurchaseOrder, PurchaseOrderLine, Shipment, Supplier, User, Warehouse,
)
from app.core.auth import hash_password


def seed_demo(db: Session) -> None:
    if db.scalar(select(Organization).where(Organization.slug == "demo-manufacturing")):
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
