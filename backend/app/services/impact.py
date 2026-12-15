from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class ImpactResult:
    usable_inventory: Decimal
    average_daily_demand: Decimal
    coverage_days: Decimal | None
    projected_shortage_units: Decimal
    formula_version: str
    warnings: list[str]


def calculate_impact(
    *, on_hand: Decimal, reserved: Decimal, blocked: Decimal, safety_stock: Decimal,
    demand_quantity: Decimal | None, demand_days: int | None, expected_delay_days: int,
) -> ImpactResult:
    warnings: list[str] = []
    if min(on_hand, reserved, blocked, safety_stock) < 0:
        raise ValueError("Inventory quantities cannot be negative")
    if reserved + blocked > on_hand:
        warnings.append("Reserved plus blocked inventory exceeds on-hand quantity")
    usable = max(Decimal("0"), on_hand - reserved - blocked - safety_stock)
    if demand_quantity is None or not demand_days or demand_days <= 0:
        warnings.append("Demand basis is missing or invalid; coverage is unknown")
        return ImpactResult(usable, Decimal("0"), None, Decimal("0"), "impact-v1", warnings)
    if demand_quantity < 0:
        raise ValueError("Demand quantity cannot be negative")
    daily = demand_quantity / Decimal(demand_days)
    coverage = (usable / daily).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if daily else None
    expected = daily * max(0, expected_delay_days)
    shortage = max(Decimal("0"), expected - usable).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return ImpactResult(usable, daily, coverage, shortage, "impact-v1", warnings)
