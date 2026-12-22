import pandas as pd
import pytest

from src.data_loader import load_bookings
from src.customer_intelligence import (
    calculate_rfm,
    segment_performance,
    customer_kpis,
)


@pytest.fixture
def bookings():
    return load_bookings()


@pytest.fixture
def rfm(bookings):
    return calculate_rfm(bookings)


def test_unique_customer_count(rfm):
    assert len(rfm) == 249
    assert rfm["customer_id"].is_unique


def test_booking_reconciliation(rfm):
    assert rfm["frequency"].sum() == 500


def test_revenue_reconciliation(rfm):
    assert rfm["monetary"].sum() == 548404


def test_ancillary_reconciliation(rfm):
    assert rfm["ancillary_revenue"].sum() == 75858


def test_repeat_customers(rfm):
    kpis = customer_kpis(rfm)

    assert kpis["repeat_customers"] == 152

    assert kpis["repeat_customer_rate"] == pytest.approx(
        152 / 249
    )


def test_all_customers_segmented(rfm):
    assert rfm["segment"].notna().all()

    assert set(rfm["segment"]).issubset({
        "Champions",
        "Active repeat",
        "Recent single-booking",
        "At-risk repeat",
        "Dormant",
        "Occasional",
    })


def test_segment_reconciliation(rfm):
    summary = segment_performance(rfm)

    assert summary["customers"].sum() == 249
    assert summary["bookings"].sum() == 500
    assert summary["revenue"].sum() == 548404

    assert summary["revenue_share"].sum() == pytest.approx(1)


def test_dormant_recency(rfm):
    dormant = rfm[rfm["segment"] == "Dormant"]

    assert (dormant["recency"] >= 180).all()


def test_historical_cutoff(bookings):
    cutoff = pd.Timestamp("2025-07-01")

    historical = calculate_rfm(
        bookings,
        as_of=cutoff,
    )

    expected = bookings[
        bookings["booking_date"] < cutoff
    ]

    assert historical["frequency"].sum() == len(expected)

    assert (historical["last_booking"] < cutoff).all()

    assert historical["monetary"].sum() == (
        expected["total_revenue_sar"].sum()
    )


def test_empty_dataset_rejected(bookings):
    with pytest.raises(ValueError):
        calculate_rfm(bookings.iloc[0:0])
