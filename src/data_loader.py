from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DATA_PATH = (
    PROJECT_ROOT / "data" / "raw" / "airline_bookings.csv"
)

REQUIRED_COLUMNS = {
    "booking_id",
    "customer_id",
    "booking_date",
    "departure_date",
    "origin",
    "destination",
    "route",
    "booking_channel",
    "trip_type",
    "customer_type",
    "loyalty_tier",
    "passengers",
    "base_fare_sar",
    "ancillary_revenue_sar",
    "total_revenue_sar",
    "lead_time_days",
    "repeat_customer",
    "lead_time_band",
}

REVENUE_COLUMNS = [
    "base_fare_sar",
    "ancillary_revenue_sar",
    "total_revenue_sar",
]


def validate_bookings(df: pd.DataFrame) -> pd.DataFrame:
    """Validate booking records and standardise data types."""

    df = df.copy()

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if df.empty:
        raise ValueError("Booking dataset is empty.")

    if df[list(REQUIRED_COLUMNS)].isna().any().any():
        raise ValueError("Missing values detected in booking data.")

    if df["booking_id"].duplicated().any():
        raise ValueError("Duplicate booking IDs detected.")

    for column in ["booking_date", "departure_date"]:
        df[column] = pd.to_datetime(
            df[column],
            format="%Y-%m-%d",
            errors="raise",
        )

    numeric_columns = [
        "passengers",
        "lead_time_days",
        *REVENUE_COLUMNS,
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        )

        if not np.isfinite(df[column]).all():
            raise ValueError(
                f"Invalid numeric values in {column}."
            )

    if (df["passengers"] <= 0).any():
        raise ValueError(
            "Passenger counts must be greater than zero."
        )

    for column in ["passengers", "lead_time_days"]:
        if (df[column] % 1 != 0).any():
            raise ValueError(
                f"{column} must contain whole numbers."
            )

        df[column] = df[column].astype("int64")

    if (df[REVENUE_COLUMNS] < 0).any().any():
        raise ValueError("Negative revenue detected.")

    calculated_revenue = (
        df["base_fare_sar"]
        + df["ancillary_revenue_sar"]
    )

    if not np.isclose(
        calculated_revenue,
        df["total_revenue_sar"],
        atol=0.005,
        rtol=0,
    ).all():
        raise ValueError(
            "Total revenue does not match fare plus ancillaries."
        )

    calculated_lead_time = (
        df["departure_date"] - df["booking_date"]
    ).dt.days

    if (calculated_lead_time < 0).any():
        raise ValueError(
            "Departure date precedes booking date."
        )

    if not calculated_lead_time.eq(
        df["lead_time_days"]
    ).all():
        raise ValueError("Incorrect booking lead times detected.")

    expected_route = (
        df["origin"] + "-" + df["destination"]
    )

    if not expected_route.eq(df["route"]).all():
        raise ValueError("Inconsistent route identifiers detected.")

    return df


def load_bookings(
    path: Path = DEFAULT_DATA_PATH,
) -> pd.DataFrame:
    """Load and validate the airline booking dataset."""

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Booking dataset not found: {path}"
        )

    df = pd.read_csv(path)

    return validate_bookings(df)


if __name__ == "__main__":
    bookings = load_bookings()

    print("PASS | Booking dataset validated")
    print(f"Bookings: {len(bookings):,}")
    print(
        f"Unique customers: "
        f"{bookings['customer_id'].nunique():,}"
    )
    print(
        f"Booked passengers: "
        f"{bookings['passengers'].sum():,}"
    )
    print(
        f"Total revenue: SAR "
        f"{bookings['total_revenue_sar'].sum():,.2f}"
    )
    print(
        f"Ancillary revenue: SAR "
        f"{bookings['ancillary_revenue_sar'].sum():,.2f}"
    )
