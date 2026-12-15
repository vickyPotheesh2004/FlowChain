from decimal import Decimal
from app.services.recovery import plan_recovery, production_exposure, supplier_reliability


def test_recovery_options_are_constraint_aware() -> None:
    options = plan_recovery(coverage_days=Decimal("5"), delay_days=9, has_approved_alternate=False, transferable_units=Decimal("0"), production_exposed=True)
    assert {o["action_type"] for o in options} == {"expedite_shipment", "alternate_supplier", "warehouse_transfer", "production_reschedule"}
    assert next(o for o in options if o["action_type"] == "warehouse_transfer")["feasibility"] == "NOT_FEASIBLE"


def test_supplier_reliability_is_deterministic() -> None:
    assert supplier_reliability(on_time_shipments=8, total_shipments=10)["value"] == 0.8


def test_production_exposure_reports_shortage() -> None:
    assert production_exposure(required_units=Decimal("100"), usable_units=Decimal("70"))["shortage_units"] == "30"
