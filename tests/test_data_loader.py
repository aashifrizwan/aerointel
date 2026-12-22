import pandas as pd
import pytest

from src.data_loader import load_bookings, validate_bookings


@pytest.fixture
def bookings():
    return load_bookings()


def test_dataset_baseline(bookings):
    assert len(bookings) == 500
    assert bookings["customer_id"].nunique() == 249
    assert bookings["passengers"].sum() == 845
    assert bookings["total_revenue_sar"].sum() == 548404
    assert bookings["ancillary_revenue_sar"].sum() == 75858


def test_duplicate_booking_rejected(bookings):
    invalid = pd.concat(
        [bookings, bookings.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="Duplicate booking"):
        validate_bookings(invalid)


def test_invalid_revenue_rejected(bookings):
    bookings.loc[0, "total_revenue_sar"] += 100

    with pytest.raises(ValueError, match="Total revenue"):
        validate_bookings(bookings)


def test_invalid_passenger_count_rejected(bookings):
    bookings.loc[0, "passengers"] = 0

    with pytest.raises(ValueError, match="Passenger counts"):
        validate_bookings(bookings)


def test_missing_column_rejected(bookings):
    invalid = bookings.drop(columns=["booking_id"])

    with pytest.raises(ValueError, match="Missing required"):
        validate_bookings(invalid)


def test_invalid_lead_time_rejected(bookings):
    bookings.loc[0, "lead_time_days"] += 5

    with pytest.raises(ValueError, match="Incorrect booking"):
        validate_bookings(bookings)


def test_invalid_route_rejected(bookings):
    bookings.loc[0, "route"] = "INVALID"

    with pytest.raises(ValueError, match="Inconsistent route"):
        validate_bookings(bookings)


def test_missing_file_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_bookings(tmp_path / "missing.csv")
