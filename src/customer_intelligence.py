import numpy as np
import pandas as pd


def calculate_rfm(
    df: pd.DataFrame,
    as_of=None,
) -> pd.DataFrame:
    """Calculate RFM metrics using bookings before an analysis date."""

    if df.empty:
        raise ValueError("Customer analysis requires booking data.")

    if as_of is None:
        as_of = (
            df["booking_date"].max().normalize()
            + pd.Timedelta(days=1)
        )
    else:
        as_of = pd.Timestamp(as_of).normalize()

    historical = df[
        df["booking_date"] < as_of
    ].copy()

    if historical.empty:
        raise ValueError(
            "No booking history before the analysis date."
        )

    rfm = (
        historical.groupby("customer_id")
        .agg(
            last_booking=("booking_date", "max"),
            first_booking=("booking_date", "min"),
            frequency=("booking_id", "nunique"),
            monetary=("total_revenue_sar", "sum"),
            ancillary_revenue=("ancillary_revenue_sar", "sum"),
            booked_passengers=("passengers", "sum"),
        )
        .reset_index()
    )

    rfm["recency"] = (
        as_of - rfm["last_booking"]
    ).dt.days

    rfm["average_booking_value"] = (
        rfm["monetary"] / rfm["frequency"]
    )

    rfm["is_repeat_customer"] = (
        rfm["frequency"] > 1
    )

    high_value_threshold = rfm["monetary"].quantile(0.75)

    conditions = [
        rfm["recency"] >= 180,

        (
            (rfm["recency"] <= 90)
            & (rfm["frequency"] >= 3)
            & (rfm["monetary"] >= high_value_threshold)
        ),

        (
            (rfm["recency"] <= 90)
            & (rfm["frequency"] >= 2)
        ),

        (
            (rfm["recency"] <= 30)
            & (rfm["frequency"] == 1)
        ),

        (
            (rfm["recency"] >= 91)
            & (rfm["frequency"] >= 2)
        ),
    ]

    segments = [
        "Dormant",
        "Champions",
        "Active repeat",
        "Recent single-booking",
        "At-risk repeat",
    ]

    rfm["segment"] = np.select(
        conditions,
        segments,
        default="Occasional",
    )

    return (
        rfm.sort_values("monetary", ascending=False)
        .reset_index(drop=True)
    )


def segment_performance(
    rfm: pd.DataFrame,
) -> pd.DataFrame:
    """Summarise customer segment performance."""

    summary = (
        rfm.groupby("segment")
        .agg(
            customers=("customer_id", "nunique"),
            bookings=("frequency", "sum"),
            revenue=("monetary", "sum"),
            ancillary_revenue=("ancillary_revenue", "sum"),
            average_recency=("recency", "mean"),
            average_frequency=("frequency", "mean"),
            average_customer_value=("monetary", "mean"),
        )
        .reset_index()
    )

    total_customers = summary["customers"].sum()
    total_revenue = summary["revenue"].sum()

    summary["customer_share"] = (
        summary["customers"] / total_customers
        if total_customers else 0.0
    )

    summary["revenue_share"] = (
        summary["revenue"] / total_revenue
        if total_revenue else 0.0
    )

    return (
        summary.sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )


def customer_kpis(rfm: pd.DataFrame) -> dict:
    """Calculate customer portfolio metrics."""

    customers = len(rfm)
    repeat_customers = int(
        rfm["is_repeat_customer"].sum()
    )

    return {
        "customers": customers,
        "repeat_customers": repeat_customers,
        "repeat_customer_rate": (
            repeat_customers / customers
            if customers else 0.0
        ),
        "average_customer_value": (
            float(rfm["monetary"].mean())
            if customers else 0.0
        ),
        "average_booking_frequency": (
            float(rfm["frequency"].mean())
            if customers else 0.0
        ),
        "dormant_customers": int(
            (rfm["segment"] == "Dormant").sum()
        ),
        "champions": int(
            (rfm["segment"] == "Champions").sum()
        ),
        "at_risk_customers": int(
            (rfm["segment"] == "At-risk repeat").sum()
        ),
    }


if __name__ == "__main__":
    from src.data_loader import load_bookings

    bookings = load_bookings()

    rfm = calculate_rfm(bookings)
    summary = segment_performance(rfm)
    kpis = customer_kpis(rfm)

    print("\nCUSTOMER INTELLIGENCE")

    for key, value in kpis.items():
        print(f"{key}: {value:,.4f}")

    print("\nSEGMENT PERFORMANCE")
    print(summary.round(2).to_string(index=False))

    print("\nTOP 10 CUSTOMERS")
    print(
        rfm[
            [
                "customer_id",
                "recency",
                "frequency",
                "monetary",
                "segment",
            ]
        ].head(10).to_string(index=False)
    )
