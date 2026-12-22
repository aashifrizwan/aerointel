import pandas as pd
import plotly.express as px
import streamlit as st

from src.route_economics import (
    load_operations,
    network_performance,
    calculate_route_economics,
)


st.set_page_config(
    page_title="Network Economics | AeroIntel",
    layout="wide",
)

COLOUR = "#355C8C"


@st.cache_data
def get_operations():
    return load_operations()


def sar(value):
    return f"SAR {value:,.2f}"


def pct(value):
    return f"{value:.1%}" if value is not None else "N/A"


operations = get_operations()
network = network_performance(operations)

st.title("Network Economics")
st.caption(
    "Route operating contribution, capacity and unit economics"
)
st.caption("Illustrative operating month | Synthetic data")


# Network performance

total_ask = network["ask"].sum()
total_rpk = network["rpk"].sum()
total_revenue = network["total_revenue"].sum()
total_cost = network["total_operating_cost"].sum()

network_contribution = total_revenue - total_cost

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Network revenue",
    sar(total_revenue),
)

col2.metric(
    "Network operating contribution",
    sar(network_contribution),
)

col3.metric(
    "Network load factor",
    pct(total_rpk / total_ask),
)

col4.metric(
    "Flights operated",
    f"{network['flights'].sum():,}",
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "ASK",
    f"{total_ask:,.0f}",
)

col2.metric(
    "RPK",
    f"{total_rpk:,.0f}",
)

col3.metric(
    "RASK",
    f"{total_revenue / total_ask:.4f} SAR",
)

col4.metric(
    "CASK",
    f"{total_cost / total_ask:.4f} SAR",
)


# Directional route performance

st.subheader("Route Performance")

display = network[
    [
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
].copy()

for column in [
    "load_factor",
    "break_even_load_factor",
]:
    display[column] = display[column].map(
        lambda value: pct(value)
        if pd.notna(value) else "N/A"
    )

display.columns = [
    "Route",
    "Flights",
    "Passengers",
    "Load Factor",
    "Revenue (SAR)",
    "Operating Costs (SAR)",
    "Contribution (SAR)",
    "RASK (SAR)",
    "CASK (SAR)",
    "Break-even LF",
]

st.dataframe(
    display.round(4),
    hide_index=True,
)

chart_data = network.sort_values(
    "operating_contribution"
).copy()

chart_data["result"] = chart_data[
    "operating_contribution"
].map(
    lambda value: "Positive" if value >= 0 else "Negative"
)

fig = px.bar(
    chart_data,
    x="operating_contribution",
    y="route",
    orientation="h",
    color="result",
    color_discrete_map={
        "Positive": COLOUR,
        "Negative": "#B54747",
    },
    labels={
        "operating_contribution": "Operating contribution (SAR)",
        "route": "",
    },
)

fig.update_layout(
    height=320,
    showlegend=False,
)

st.plotly_chart(fig)

st.divider()


# Route scenario simulator

st.subheader("Route Scenario Simulator")

routes = sorted(operations["route"].unique())

selected_route = st.selectbox(
    "Directional route",
    routes,
    index=routes.index("RUH-DXB"),
    key="selected_route",
)

baseline = operations[
    operations["route"] == selected_route
].iloc[0]

baseline_result = network[
    network["route"] == selected_route
].iloc[0]

st.caption(
    f"{baseline['aircraft_type']} | "
    f"{baseline['distance_km']:,.0f} km modelled sector distance"
)


# Adjustable operating assumptions

col1, col2, col3 = st.columns(3)

with col1:
    seats = st.number_input(
        "Seats per flight",
        min_value=1,
        max_value=850,
        value=int(baseline["seats_per_flight"]),
        step=1,
        key=f"seats_{selected_route}",
    )

    flights = st.number_input(
        "Flights in operating period",
        min_value=1,
        max_value=10000,
        value=int(baseline["flights"]),
        step=1,
        key=f"flights_{selected_route}",
    )

    demand = st.number_input(
        "Passenger demand",
        min_value=0,
        value=int(baseline["passengers"]),
        step=100,
        key=f"demand_{selected_route}",
    )

with col2:
    fare = st.number_input(
        "Average fare (SAR)",
        min_value=0.0,
        value=float(baseline["average_fare_sar"]),
        step=10.0,
        key=f"fare_{selected_route}",
    )

    ancillary = st.number_input(
        "Ancillary revenue per passenger (SAR)",
        min_value=0.0,
        value=float(baseline["ancillary_per_passenger_sar"]),
        step=5.0,
        key=f"ancillary_{selected_route}",
    )

    variable_cost = st.number_input(
        "Variable cost per passenger (SAR)",
        min_value=0.0,
        value=float(
            baseline["variable_cost_per_passenger_sar"]
        ),
        step=5.0,
        key=f"variable_{selected_route}",
    )

with col3:
    fuel = st.number_input(
        "Fuel cost per flight (SAR)",
        min_value=0.0,
        value=float(baseline["fuel_cost_per_flight_sar"]),
        step=1000.0,
        key=f"fuel_{selected_route}",
    )

    nonfuel = st.number_input(
        "Non-fuel cost per flight (SAR)",
        min_value=0.0,
        value=float(
            baseline["nonfuel_cost_per_flight_sar"]
        ),
        step=1000.0,
        key=f"nonfuel_{selected_route}",
    )


# Apply capacity constraints

capacity = seats * flights

carried_passengers = min(demand, capacity)

unserved_demand = max(demand - capacity, 0)

scenario = calculate_route_economics(
    seats_per_flight=seats,
    distance_km=float(baseline["distance_km"]),
    flights=flights,
    passengers=carried_passengers,
    average_fare_sar=fare,
    ancillary_per_passenger_sar=ancillary,
    fuel_cost_per_flight_sar=fuel,
    nonfuel_cost_per_flight_sar=nonfuel,
    variable_cost_per_passenger_sar=variable_cost,
)

if unserved_demand > 0:
    st.warning(
        f"{unserved_demand:,} passengers exceed "
        "available capacity in this scenario."
    )


# Scenario results

contribution_change = (
    scenario["operating_contribution"]
    - baseline_result["operating_contribution"]
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Route contribution",
    sar(scenario["operating_contribution"]),
    delta=sar(contribution_change),
)

col2.metric(
    "Scenario load factor",
    pct(scenario["load_factor"]),
)

col3.metric(
    "Break-even load factor",
    pct(scenario["break_even_load_factor"]),
)

col4.metric(
    "Unserved demand",
    f"{unserved_demand:,}",
)


# Scenario unit economics

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Scenario RASK",
    f"{scenario['rask']:.4f} SAR",
)

col2.metric(
    "Scenario CASK",
    f"{scenario['cask']:.4f} SAR",
)

unit_contribution = (
    scenario["rask"] - scenario["cask"]
)

col3.metric(
    "RASK - CASK",
    f"{unit_contribution:.4f} SAR",
)

yield_value = scenario["passenger_yield"]

col4.metric(
    "Passenger yield",
    f"{yield_value:.4f} SAR"
    if yield_value is not None else "N/A",
)

st.caption(
    "Unit revenue, cost and contribution are expressed "
    "per available seat-kilometre. Passenger yield is "
    "expressed per revenue passenger-kilometre."
)

belf = scenario["break_even_load_factor"]

if belf is None:
    st.warning(
        "Passenger revenue does not exceed variable "
        "passenger costs. A conventional break-even "
        "load factor cannot be calculated."
    )

elif belf > 1:
    st.warning(
        "Break-even is unattainable at the specified "
        "capacity, revenue and cost assumptions."
    )


# Comparison table

comparison = pd.DataFrame({
    "Metric": [
        "Available seats",
        "Revenue passengers",
        "Passenger fare revenue (SAR)",
        "Ancillary revenue (SAR)",
        "Total revenue (SAR)",
        "Fuel costs (SAR)",
        "Non-fuel costs (SAR)",
        "Variable passenger costs (SAR)",
        "Total operating costs (SAR)",
        "Operating contribution (SAR)",
        "RASK (SAR)",
        "CASK (SAR)",
    ],
    "Baseline": [
        baseline_result["available_seats"],
        baseline_result["passengers"],
        baseline_result["fare_revenue"],
        baseline_result["ancillary_revenue"],
        baseline_result["total_revenue"],
        baseline_result["fuel_cost"],
        baseline_result["nonfuel_cost"],
        baseline_result["passenger_cost"],
        baseline_result["total_operating_cost"],
        baseline_result["operating_contribution"],
        baseline_result["rask"],
        baseline_result["cask"],
    ],
    "Scenario": [
        scenario["available_seats"],
        carried_passengers,
        scenario["fare_revenue"],
        scenario["ancillary_revenue"],
        scenario["total_revenue"],
        scenario["fuel_cost"],
        scenario["nonfuel_cost"],
        scenario["passenger_cost"],
        scenario["total_operating_cost"],
        scenario["operating_contribution"],
        scenario["rask"],
        scenario["cask"],
    ],
})

comparison["Change"] = (
    comparison["Scenario"] - comparison["Baseline"]
)

st.dataframe(
    comparison.round(4),
    hide_index=True,
)


# Load factor sensitivity

st.subheader("Load Factor Sensitivity")

sensitivity = []

for load in range(0, 101, 5):

    passengers = round(capacity * load / 100)

    result = calculate_route_economics(
        seats_per_flight=seats,
        distance_km=float(baseline["distance_km"]),
        flights=flights,
        passengers=passengers,
        average_fare_sar=fare,
        ancillary_per_passenger_sar=ancillary,
        fuel_cost_per_flight_sar=fuel,
        nonfuel_cost_per_flight_sar=nonfuel,
        variable_cost_per_passenger_sar=variable_cost,
    )

    sensitivity.append({
        "Load Factor (%)": load,
        "Operating Contribution (SAR)": (
            result["operating_contribution"]
        ),
    })

sensitivity = pd.DataFrame(sensitivity)

fig = px.line(
    sensitivity,
    x="Load Factor (%)",
    y="Operating Contribution (SAR)",
    markers=True,
    color_discrete_sequence=[COLOUR],
)

fig.add_hline(
    y=0,
    line_dash="dash",
    line_color="#667085",
)

if belf is not None and 0 <= belf <= 1:
    fig.add_vline(
        x=belf * 100,
        line_dash="dot",
        line_color="#B54747",
        annotation_text="Break-even",
    )

fig.update_layout(height=350)

st.plotly_chart(fig)

with st.expander("Model methodology and limitations"):
    st.markdown("""
- All operational data and financial assumptions are synthetic.
- Flight costs are modelled as fuel and non-fuel expenses.
- Variable passenger costs depend on carried passenger volume.
- Passenger demand is capped at available seat capacity.
- Fare changes do not automatically alter demand.
- Capacity and frequency changes do not automatically
  alter per-flight cost assumptions.
- Network-level load factor, RASK and CASK are calculated
  from aggregate totals.
- Operating contribution is not fully allocated airline profit.
- Aircraft utilisation, connecting traffic, cargo and corporate
  overheads are outside the scope of this model.
""")
