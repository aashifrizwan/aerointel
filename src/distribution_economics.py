import math

import pandas as pd

from src.commercial_metrics import channel_performance


DEFAULT_COST_RATES = {
    "Website": 0.025,
    "Mobile App": 0.020,
    "Online Travel Agency": 0.100,
    "Travel Agent": 0.080,
}


def calculate_channel_economics(
    df: pd.DataFrame,
    cost_rates: dict,
    fixed_costs: dict | None = None,
) -> pd.DataFrame:
    """Estimate channel-level distribution economics."""

    fixed_costs = fixed_costs or {}

    result = channel_performance(df).copy()

    channels = set(result["booking_channel"])

    missing = channels - set(cost_rates)

    if missing:
        raise ValueError(
            f"Missing distribution cost rates: {sorted(missing)}"
        )

    for channel in channels:
        rate = float(cost_rates[channel])
        fee = float(fixed_costs.get(channel, 0))

        if not math.isfinite(rate) or not 0 <= rate <= 1:
            raise ValueError(
                f"Invalid cost rate for {channel}"
            )

        if not math.isfinite(fee) or fee < 0:
            raise ValueError(
                f"Invalid fixed cost for {channel}"
            )

    result["cost_rate"] = (
        result["booking_channel"].map(cost_rates).astype(float)
    )

    result["fixed_cost_per_booking"] = (
        result["booking_channel"]
        .map(fixed_costs)
        .fillna(0)
        .astype(float)
    )

    result["distribution_cost"] = (
        result["total_revenue"] * result["cost_rate"]
        + result["bookings"] * result["fixed_cost_per_booking"]
    )

    result["revenue_after_distribution"] = (
        result["total_revenue"]
        - result["distribution_cost"]
    )

    result["distribution_cost_per_booking"] = (
        result["distribution_cost"]
        / result["bookings"]
    )

    return result


def simulate_channel_migration(
    economics: pd.DataFrame,
    source_channel: str,
    target_channel: str,
    migration_share: float,
    acquisition_cost_per_booking: float = 0,
    implementation_cost: float = 0,
) -> dict:
    """Model channel migration under unchanged total demand."""

    if source_channel == target_channel:
        raise ValueError(
            "Source and target channels must be different."
        )

    if (
        not math.isfinite(migration_share)
        or not 0 <= migration_share <= 1
    ):
        raise ValueError(
            "Migration share must be between zero and one."
        )

    for cost in [
        acquisition_cost_per_booking,
        implementation_cost,
    ]:
        if not math.isfinite(cost) or cost < 0:
            raise ValueError(
                "Additional costs must be non-negative."
            )

    indexed = economics.set_index("booking_channel")

    if (
        source_channel not in indexed.index
        or target_channel not in indexed.index
    ):
        raise ValueError("Unknown distribution channel.")

    source = indexed.loc[source_channel]
    target = indexed.loc[target_channel]

    source_bookings = int(source["bookings"])

    migrated_bookings = min(
        source_bookings,
        math.floor(source_bookings * migration_share + 0.5),
    )

    average_booking_value = float(
        source["average_booking_value"]
    )

    migrated_revenue = (
        migrated_bookings * average_booking_value
    )

    avoided_distribution_cost = (
        migrated_revenue * source["cost_rate"]
        + migrated_bookings
        * source["fixed_cost_per_booking"]
    )

    new_distribution_cost = (
        migrated_revenue * target["cost_rate"]
        + migrated_bookings
        * target["fixed_cost_per_booking"]
    )

    gross_savings = (
        avoided_distribution_cost
        - new_distribution_cost
    )

    additional_acquisition_cost = (
        migrated_bookings * acquisition_cost_per_booking
    )

    applied_implementation_cost = (
        implementation_cost if migrated_bookings else 0
    )

    net_savings = (
        gross_savings
        - additional_acquisition_cost
        - applied_implementation_cost
    )

    baseline_distribution_cost = float(
        economics["distribution_cost"].sum()
    )

    projected_distribution_cost = (
        baseline_distribution_cost - gross_savings
    )

    total_revenue = float(
        economics["total_revenue"].sum()
    )

    break_even_acquisition_cost = (
        (gross_savings - applied_implementation_cost)
        / migrated_bookings
        if migrated_bookings else None
    )

    return {
        "source_channel": source_channel,
        "target_channel": target_channel,
        "source_bookings": source_bookings,
        "migrated_bookings": migrated_bookings,
        "migrated_revenue": migrated_revenue,

        "remaining_source_bookings": (
            source_bookings - migrated_bookings
        ),

        "projected_target_bookings": (
            int(target["bookings"]) + migrated_bookings
        ),

        "avoided_distribution_cost": (
            avoided_distribution_cost
        ),

        "new_distribution_cost": new_distribution_cost,
        "gross_distribution_savings": gross_savings,

        "additional_acquisition_cost": (
            additional_acquisition_cost
        ),

        "implementation_cost": applied_implementation_cost,
        "net_savings": net_savings,

        "baseline_distribution_cost": (
            baseline_distribution_cost
        ),

        "projected_distribution_cost": (
            projected_distribution_cost
        ),

        "baseline_revenue_after_costs": (
            total_revenue - baseline_distribution_cost
        ),

        "projected_revenue_after_costs": (
            total_revenue
            - projected_distribution_cost
            - additional_acquisition_cost
            - applied_implementation_cost
        ),

        "break_even_acquisition_cost": (
            break_even_acquisition_cost
        ),
    }


if __name__ == "__main__":
    from src.data_loader import load_bookings

    bookings = load_bookings()

    economics = calculate_channel_economics(
        bookings,
        DEFAULT_COST_RATES,
    )

    print("\nBASELINE CHANNEL ECONOMICS")

    print(
        economics[
            [
                "booking_channel",
                "bookings",
                "total_revenue",
                "cost_rate",
                "distribution_cost",
                "revenue_after_distribution",
            ]
        ].round(2).to_string(index=False)
    )

    scenario = simulate_channel_migration(
        economics,
        source_channel="Online Travel Agency",
        target_channel="Website",
        migration_share=0.25,
        acquisition_cost_per_booking=20,
        implementation_cost=0,
    )

    print("\nOTA TO WEBSITE MIGRATION SCENARIO")

    for key, value in scenario.items():
        if isinstance(value, (int, float)):
            print(f"{key}: {value:,.2f}")
        else:
            print(f"{key}: {value}")
