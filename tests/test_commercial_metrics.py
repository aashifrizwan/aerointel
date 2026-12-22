import pytest

from src.data_loader import load_bookings
from src.commercial_metrics import (
    calculate_kpis,
    route_performance,
    channel_performance,
    monthly_performance,
)


@pytest.fixture
def bookings():
    return load_bookings()


def test_headline_kpis(bookings):
    kpis = calculate_kpis(bookings)

    assert kpis["bookings"] == 500
    assert kpis["passengers"] == 845
    assert kpis["unique_customers"] == 249
    assert kpis["total_revenue"] == 548404
    assert kpis["base_fare_revenue"] == 472546
    assert kpis["ancillary_revenue"] == 75858


def test_average_booking_value(bookings):
    kpis = calculate_kpis(bookings)

    assert kpis["average_booking_value"] == pytest.approx(
        548404 / 500
    )


def test_ancillary_per_passenger(bookings):
    kpis = calculate_kpis(bookings)

    assert kpis["ancillary_per_passenger"] == pytest.approx(
        75858 / 845
    )


def test_direct_booking_share(bookings):
    kpis = calculate_kpis(bookings)

    assert kpis["direct_bookings"] == 376
    assert kpis["direct_booking_share"] == pytest.approx(0.752)


def test_route_revenue_reconciliation(bookings):
    routes = route_performance(bookings)

    assert len(routes) == 12
    assert routes["total_revenue"].sum() == 548404
    assert routes["bookings"].sum() == 500


def test_channel_revenue_reconciliation(bookings):
    channels = channel_performance(bookings)

    assert len(channels) == 4
    assert channels["total_revenue"].sum() == 548404
    assert channels["bookings"].sum() == 500


def test_monthly_revenue_reconciliation(bookings):
    monthly = monthly_performance(bookings)

    assert len(monthly) == 12
    assert monthly["total_revenue"].sum() == 548404
    assert monthly["bookings"].sum() == 500


def test_empty_filtered_dataset(bookings):
    kpis = calculate_kpis(bookings.iloc[0:0])

    assert kpis["bookings"] == 0
    assert kpis["total_revenue"] == 0
    assert kpis["average_booking_value"] == 0
    assert kpis["ancillary_per_passenger"] == 0


def test_filtered_route(bookings):
    filtered = bookings[bookings["route"] == "JED-CAI"]

    kpis = calculate_kpis(filtered)

    assert kpis["bookings"] == 57
    assert kpis["total_revenue"] == 64781
