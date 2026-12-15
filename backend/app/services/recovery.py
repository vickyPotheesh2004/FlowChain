from dataclasses import dataclass, asdict
from decimal import Decimal


@dataclass(frozen=True)
class RecoveryOption:
    action_type: str
    title: str
    feasibility: str
    expected_benefit: str
    risks: list[str]
    assumptions: list[str]
    missing_information: list[str]
    estimated_days: int | None
    estimated_cost: Decimal | None


def plan_recovery(*, coverage_days: Decimal | None, delay_days: int, has_approved_alternate: bool, transferable_units: Decimal, production_exposed: bool) -> list[dict]:
    options: list[RecoveryOption] = []
    options.append(RecoveryOption("expedite_shipment", "Expedite current shipment", "UNVERIFIED", "May reduce delay exposure", ["Expedite cost and carrier capacity are unknown"], ["Carrier can accept an expedite request"], ["Confirmed expedite ETA", "Expedite cost"], None, None))
    options.append(RecoveryOption("alternate_supplier", "Source from approved alternate supplier", "FEASIBLE" if has_approved_alternate else "UNVERIFIED", "May replace delayed supply", ["Qualification and availability risk"], [], [] if has_approved_alternate else ["Approved alternate supplier"], None, None))
    options.append(RecoveryOption("warehouse_transfer", "Transfer inventory between warehouses", "FEASIBLE" if transferable_units > 0 else "NOT_FEASIBLE", "Uses existing network stock", ["Transfer capacity and transit time"], [], [] if transferable_units > 0 else ["Transferable inventory"], None, None))
    options.append(RecoveryOption("production_reschedule", "Adjust production schedule", "FEASIBLE" if production_exposed else "UNVERIFIED", "May protect higher-priority orders", ["Customer and production commitments may move"], [], [] if production_exposed else ["Production exposure evidence"], delay_days, None))
    return [asdict(option) for option in options]


def supplier_reliability(*, on_time_shipments: int, total_shipments: int) -> dict:
    if total_shipments <= 0 or on_time_shipments < 0 or on_time_shipments > total_shipments:
        return {"value": None, "status": "UNKNOWN", "warning": "Insufficient or invalid shipment history"}
    return {"value": round(on_time_shipments / total_shipments, 4), "status": "CALCULATED", "denominator": total_shipments}


def production_exposure(*, required_units: Decimal, usable_units: Decimal) -> dict:
    if required_units < 0 or usable_units < 0:
        raise ValueError("Production quantities cannot be negative")
    return {"required_units": str(required_units), "usable_units": str(usable_units), "shortage_units": str(max(Decimal("0"), required_units - usable_units)), "exposed": usable_units < required_units}
