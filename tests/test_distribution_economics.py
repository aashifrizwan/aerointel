import pytest

from src.data_loader import load_bookings
from src.distribution_economics import (
    DEFAULT_COST_RATES,
    calculate_channel_economics,
    simulate_channel_migration,
)


@pytest.fixture
def economics():
    return calculate_channel_economics(
        load_bookings(),
        DEFAULT_COST_RATES,
    )


def simulate(economics, **kwargs):
    parameters = {
        "source_channel": "Online Travel Agency",
        "target_channel": "Website",
        "migration_share": 0.25,
    }

    parameters.update(kwargs)

    return simulate_channel_migration(
        economics,
        **parameters,
    )


def test_revenue_reconciliation(economics):
    assert economics["total_revenue"].sum() == 548404
    assert economics["bookings"].sum() == 500


def test_distribution_cost_calculation(economics):
    expected = (
        economics["total_revenue"]
        * economics["cost_rate"]
    ).sum()

    assert economics["distribution_cost"].sum() == pytest.approx(
        expected
    )


def test_migration_volume(economics):
    result = simulate(economics)

    assert result["source_bookings"] == 88
    assert result["migrated_bookings"] == 22
    assert result["remaining_source_bookings"] == 66
    assert result["projected_target_bookings"] == 224


def test_gross_savings(economics):
    result = simulate(economics)

    expected = (
        result["migrated_revenue"] * (0.10 - 0.025)
    )

    assert result["gross_distribution_savings"] == pytest.approx(
        expected
    )


def test_acquisition_cost(economics):
    result = simulate(
        economics,
        acquisition_cost_per_booking=20,
        implementation_cost=100,
    )

    assert result["additional_acquisition_cost"] == 440

    assert result["net_savings"] == pytest.approx(
        result["gross_distribution_savings"] - 540
    )


def test_zero_migration(economics):
    result = simulate(
        economics,
        migration_share=0,
    )

    assert result["migrated_bookings"] == 0
    assert result["net_savings"] == 0
    assert result["break_even_acquisition_cost"] is None


def test_full_migration(economics):
    result = simulate(
        economics,
        migration_share=1,
    )

    assert result["migrated_bookings"] == 88
    assert result["remaining_source_bookings"] == 0


def test_scenario_reconciliation(economics):
    result = simulate(
        economics,
        acquisition_cost_per_booking=20,
    )

    difference = (
        result["projected_revenue_after_costs"]
        - result["baseline_revenue_after_costs"]
    )

    assert difference == pytest.approx(
        result["net_savings"]
    )


def test_invalid_migration_rejected(economics):
    with pytest.raises(ValueError):
        simulate(economics, migration_share=1.5)


def test_same_channel_rejected(economics):
    with pytest.raises(ValueError):
        simulate(
            economics,
            target_channel="Online Travel Agency",
        )
