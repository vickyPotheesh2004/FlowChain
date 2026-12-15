from decimal import Decimal

import pytest

from app.services.impact import calculate_impact


def test_impact_is_deterministic_and_includes_formula_version() -> None:
    result = calculate_impact(
        on_hand=Decimal("250"), reserved=Decimal("40"), blocked=Decimal("10"), safety_stock=Decimal("50"),
        demand_quantity=Decimal("900"), demand_days=30, expected_delay_days=9,
    )
    assert result.usable_inventory == Decimal("150")
    assert result.average_daily_demand == Decimal("30")
    assert result.coverage_days == Decimal("5.00")
    assert result.projected_shortage_units == Decimal("120.00")
    assert result.formula_version == "impact-v1"


def test_missing_demand_is_unknown_not_zero_coverage() -> None:
    result = calculate_impact(
        on_hand=Decimal("100"), reserved=Decimal("0"), blocked=Decimal("0"), safety_stock=Decimal("0"),
        demand_quantity=None, demand_days=None, expected_delay_days=5,
    )
    assert result.coverage_days is None
    assert result.warnings


def test_negative_inventory_is_rejected() -> None:
    with pytest.raises(ValueError):
        calculate_impact(on_hand=Decimal("-1"), reserved=Decimal("0"), blocked=Decimal("0"), safety_stock=Decimal("0"), demand_quantity=None, demand_days=None, expected_delay_days=1)
