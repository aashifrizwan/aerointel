import math
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

OPERATIONS_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "flight_operations.csv"
)


def calculate_route_economics(
    seats_per_flight: int,
    distance_km: float,
    flights: int,
    passengers: int,
    average_fare_sar: float,
    ancillary_per_passenger_sar: float,
    fuel_cost_per_flight_sar: float,
    nonfuel_cost_per_flight_sar: float,
    variable_cost_per_passenger_sar: float,
) -> dict:
    """Calculate route economics over an operating period."""

    inputs = [
        seats_per_flight,
        distance_km,
        flights,
        passengers,
        average_fare_sar,
        ancillary_per_passenger_sar,
        fuel_cost_per_flight_sar,
        nonfuel_cost_per_flight_sar,
        variable_cost_per_passenger_sar,
    ]

    if any(
        not math.isfinite(value) or value < 0
        for value in inputs
    ):
        raise ValueError(
            "Economic inputs must be finite and non-negative."
        )

    if seats_per_flight <= 0:
        raise ValueError("Seat capacity must be positive.")

    if distance_km <= 0:
        raise ValueError("Distance must be positive.")

    if flights <= 0:
        raise ValueError("Flight count must be positive.")

    for value in [seats_per_flight, flights, passengers]:
        if not float(value).is_integer():
            raise ValueError(
                "Capacity, flights and passengers must be whole numbers."
            )

    available_seats = int(seats_per_flight * flights)

    if passengers > available_seats:
        raise ValueError(
            "Passengers cannot exceed available seat capacity."
        )

    ask = available_seats * distance_km
    rpk = passengers * distance_km

    load_factor = rpk / ask

    fare_revenue = passengers * average_fare_sar

    ancillary_revenue = (
        passengers * ancillary_per_passenger_sar
    )

    total_revenue = fare_revenue + ancillary_revenue

    fuel_cost = (
        flights * fuel_cost_per_flight_sar
    )

    nonfuel_cost = (
        flights * nonfuel_cost_per_flight_sar
    )

    passenger_cost = (
        passengers * variable_cost_per_passenger_sar
    )

    fixed_flight_cost = fuel_cost + nonfuel_cost

    total_operating_cost = (
        fixed_flight_cost + passenger_cost
    )

    operating_contribution = (
        total_revenue - total_operating_cost
    )

    contribution_margin = (
        operating_contribution / total_revenue
        if total_revenue else None
    )

    passenger_yield = fare_revenue / rpk if rpk else None

    rask = total_revenue / ask
    cask = total_operating_cost / ask

    contribution_per_passenger = (
        average_fare_sar
        + ancillary_per_passenger_sar
        - variable_cost_per_passenger_sar
    )

    break_even_load_factor = (
        fixed_flight_cost
        / (available_seats * contribution_per_passenger)
        if contribution_per_passenger > 0
        else None
    )

    return {
        "available_seats": available_seats,
        "ask": ask,
        "rpk": rpk,
        "load_factor": load_factor,
        "fare_revenue": fare_revenue,
        "ancillary_revenue": ancillary_revenue,
        "total_revenue": total_revenue,
        "fuel_cost": fuel_cost,
        "nonfuel_cost": nonfuel_cost,
        "passenger_cost": passenger_cost,
        "total_operating_cost": total_operating_cost,
        "operating_contribution": operating_contribution,
        "contribution_margin": contribution_margin,
        "passenger_yield": passenger_yield,
        "rask": rask,
        "cask": cask,
        "break_even_load_factor": break_even_load_factor,
    }


def load_operations(
    path: Path = OPERATIONS_PATH,
) -> pd.DataFrame:
    """Load the synthetic operational dataset."""

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    return pd.read_csv(path)


def network_performance(
    operations: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate economics for each directional route."""

    if operations.empty:
        raise ValueError("Operational dataset is empty.")

    if operations["route"].duplicated().any():
        raise ValueError(
            "Expected one record per directional route."
        )

    rows = []

    for _, row in operations.iterrows():

        metrics = calculate_route_economics(
            seats_per_flight=row["seats_per_flight"],
            distance_km=row["distance_km"],
            flights=row["flights"],
            passengers=row["passengers"],
            average_fare_sar=row["average_fare_sar"],
            ancillary_per_passenger_sar=(
                row["ancillary_per_passenger_sar"]
            ),
            fuel_cost_per_flight_sar=(
                row["fuel_cost_per_flight_sar"]
            ),
            nonfuel_cost_per_flight_sar=(
                row["nonfuel_cost_per_flight_sar"]
            ),
            variable_cost_per_passenger_sar=(
                row["variable_cost_per_passenger_sar"]
            ),
        )

        rows.append({
            **row.to_dict(),
            **metrics,
        })

    return (
        pd.DataFrame(rows)
        .sort_values(
            "operating_contribution",
            ascending=False,
        )
        .reset_index(drop=True)
    )


if __name__ == "__main__":

    operations = load_operations()

    results = network_performance(operations)

    print("\nNETWORK ECONOMICS")

    columns = [
        "route",
        "flights",
        "passengers",
        "load_factor",
        "total_revenue",
        "total_operating_cost",
        "operating_contribution",
        "rask",
        "cask",
        "break_even_load_factor",
    ]

    print(results[columns].round(4).to_string(index=False))

    print("\nNETWORK SUMMARY")

    print(
        f"Total revenue: SAR "
        f"{results['total_revenue'].sum():,.2f}"
    )

    print(
        f"Operating contribution: SAR "
        f"{results['operating_contribution'].sum():,.2f}"
    )
