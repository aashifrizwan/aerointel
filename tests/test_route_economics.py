import pytest

from src.route_economics import (
    calculate_route_economics,
    load_operations,
    network_performance,
)


@pytest.fixture
def parameters():
    return {
        "seats_per_flight": 100,
        "distance_km": 1000,
        "flights": 10,
        "passengers": 800,
        "average_fare_sar": 400,
        "ancillary_per_passenger_sar": 50,
        "fuel_cost_per_flight_sar": 12000,
        "nonfuel_cost_per_flight_sar": 14000,
        "variable_cost_per_passenger_sar": 30,
    }


def test_capacity_metrics(parameters):
    result = calculate_route_economics(**parameters)

    assert result["available_seats"] == 1000
    assert result["ask"] == 1000000
    assert result["rpk"] == 800000

    assert result["load_factor"] == pytest.approx(0.8)


def test_revenue_metrics(parameters):
    result = calculate_route_economics(**parameters)

    assert result["fare_revenue"] == 320000
    assert result["ancillary_revenue"] == 40000
    assert result["total_revenue"] == 360000


def test_operating_costs(parameters):
    result = calculate_route_economics(**parameters)

    assert result["fuel_cost"] == 120000
    assert result["nonfuel_cost"] == 140000
    assert result["passenger_cost"] == 24000

    assert result["total_operating_cost"] == 284000


def test_operating_contribution(parameters):
    result = calculate_route_economics(**parameters)

    assert result["operating_contribution"] == 76000


def test_unit_economics(parameters):
    result = calculate_route_economics(**parameters)

    assert result["rask"] == pytest.approx(0.36)
    assert result["cask"] == pytest.approx(0.284)
    assert result["passenger_yield"] == pytest.approx(0.4)


def test_break_even_load_factor(parameters):
    result = calculate_route_economics(**parameters)

    assert result["break_even_load_factor"] == pytest.approx(
        260000 / (1000 * 420)
    )


def test_capacity_violation_rejected(parameters):
    parameters["passengers"] = 1001

    with pytest.raises(ValueError):
        calculate_route_economics(**parameters)


def test_zero_passengers(parameters):
    parameters["passengers"] = 0

    result = calculate_route_economics(**parameters)

    assert result["load_factor"] == 0
    assert result["total_revenue"] == 0
    assert result["operating_contribution"] == -260000
    assert result["passenger_yield"] is None


def test_network_dataset():
    results = network_performance(load_operations())

    assert len(results) == 6
    assert results["route"].is_unique
    assert (results["load_factor"] <= 1).all()

    assert results["operating_contribution"].sum() == pytest.approx(
        results["total_revenue"].sum()
        - results["total_operating_cost"].sum()
    )


def test_unattainable_break_even(parameters):
    parameters["average_fare_sar"] = 100

    result = calculate_route_economics(**parameters)

    assert result["break_even_load_factor"] > 1
