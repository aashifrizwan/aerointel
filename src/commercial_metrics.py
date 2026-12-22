import pandas as pd


DIRECT_DIGITAL_CHANNELS = {
    "Website",
    "Mobile App",
}


def safe_divide(numerator, denominator):
    """Return zero when the denominator is zero."""
    return numerator / denominator if denominator else 0.0


def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calculate headline airline commercial metrics."""

    bookings = int(df["booking_id"].nunique())
    passengers = int(df["passengers"].sum())
    customers = int(df["customer_id"].nunique())

    revenue = float(df["total_revenue_sar"].sum())
    base_fare = float(df["base_fare_sar"].sum())
    ancillary = float(df["ancillary_revenue_sar"].sum())

    direct = df[
        df["booking_channel"].isin(DIRECT_DIGITAL_CHANNELS)
    ]

    direct_bookings = int(direct["booking_id"].nunique())
    direct_revenue = float(direct["total_revenue_sar"].sum())

    return {
        "bookings": bookings,
        "passengers": passengers,
        "unique_customers": customers,
        "total_revenue": revenue,
        "base_fare_revenue": base_fare,
        "ancillary_revenue": ancillary,
        "average_booking_value": safe_divide(
            revenue, bookings
        ),
        "revenue_per_passenger": safe_divide(
            revenue, passengers
        ),
        "ancillary_per_passenger": safe_divide(
            ancillary, passengers
        ),
        "ancillary_revenue_share": safe_divide(
            ancillary, revenue
        ),
        "direct_bookings": direct_bookings,
        "direct_revenue": direct_revenue,
        "direct_booking_share": safe_divide(
            direct_bookings, bookings
        ),
        "direct_revenue_share": safe_divide(
            direct_revenue, revenue
        ),
    }


def aggregate_performance(
    df: pd.DataFrame,
    dimension: str,
) -> pd.DataFrame:
    """Aggregate commercial performance by a dimension."""

    result = (
        df.groupby(dimension)
        .agg(
            bookings=("booking_id", "nunique"),
            passengers=("passengers", "sum"),
            base_fare_revenue=("base_fare_sar", "sum"),
            ancillary_revenue=("ancillary_revenue_sar", "sum"),
            total_revenue=("total_revenue_sar", "sum"),
        )
        .reset_index()
    )

    result["average_booking_value"] = (
        result["total_revenue"]
        / result["bookings"].replace(0, float("nan"))
    ).fillna(0)

    result["revenue_per_passenger"] = (
        result["total_revenue"]
        / result["passengers"].replace(0, float("nan"))
    ).fillna(0)

    result["ancillary_per_passenger"] = (
        result["ancillary_revenue"]
        / result["passengers"].replace(0, float("nan"))
    ).fillna(0)

    total_revenue = result["total_revenue"].sum()
    total_bookings = result["bookings"].sum()

    result["revenue_share"] = (
        result["total_revenue"] / total_revenue
        if total_revenue else 0.0
    )

    result["booking_share"] = (
        result["bookings"] / total_bookings
        if total_bookings else 0.0
    )

    return result


def route_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Rank directional routes by booking revenue."""

    return (
        aggregate_performance(df, "route")
        .sort_values("total_revenue", ascending=False)
        .reset_index(drop=True)
    )


def channel_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Rank distribution channels by booking revenue."""

    return (
        aggregate_performance(df, "booking_channel")
        .sort_values("total_revenue", ascending=False)
        .reset_index(drop=True)
    )


def monthly_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate commercial metrics by booking month."""

    monthly = df.copy()

    monthly["month"] = (
        monthly["booking_date"]
        .dt.to_period("M")
        .astype(str)
    )

    return (
        aggregate_performance(monthly, "month")
        .sort_values("month")
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    from src.data_loader import load_bookings

    bookings = load_bookings()
    kpis = calculate_kpis(bookings)

    print("\nCOMMERCIAL KPIs")

    for name, value in kpis.items():
        print(f"{name}: {value:,.4f}")

    print("\nTOP 5 ROUTES")
    print(route_performance(bookings).head().to_string(index=False))

    print("\nCHANNEL PERFORMANCE")
    print(channel_performance(bookings).to_string(index=False))

    print("\nMONTHLY PERFORMANCE")
    print(monthly_performance(bookings).to_string(index=False))
