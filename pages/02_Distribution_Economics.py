import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import load_bookings
from src.distribution_economics import (
    DEFAULT_COST_RATES,
    calculate_channel_economics,
    simulate_channel_migration,
)


st.set_page_config(
    page_title="Distribution Economics | AeroIntel",
    layout="wide",
)

COLOUR = "#355C8C"


@st.cache_data
def get_data():
    return load_bookings()


def sar(value):
    return f"SAR {value:,.2f}"


df = get_data()

st.title("Distribution Economics")
st.caption("Channel cost of sale and direct distribution strategy")
st.caption("January–December 2025 | Synthetic booking data")


# Distribution cost assumptions

cost_rates = {}
fixed_costs = {}

with st.expander("Distribution cost assumptions"):

    st.caption(
        "Illustrative cost assumptions, not actual airline rates."
    )

    for channel, default_rate in DEFAULT_COST_RATES.items():

        left, right = st.columns(2)

        with left:
            rate = st.number_input(
                f"{channel} — Cost rate (%)",
                min_value=0.0,
                max_value=100.0,
                value=default_rate * 100,
                step=0.5,
                key=f"rate_{channel}",
            )

        with right:
            fee = st.number_input(
                f"{channel} — Fixed cost per booking (SAR)",
                min_value=0.0,
                value=0.0,
                step=1.0,
                key=f"fee_{channel}",
            )

        cost_rates[channel] = rate / 100
        fixed_costs[channel] = fee


economics = calculate_channel_economics(
    df,
    cost_rates,
    fixed_costs,
)

total_revenue = economics["total_revenue"].sum()

distribution_cost = economics["distribution_cost"].sum()

net_revenue = economics[
    "revenue_after_distribution"
].sum()

effective_rate = (
    distribution_cost / total_revenue
    if total_revenue else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Booking revenue", sar(total_revenue))

col2.metric("Distribution costs", sar(distribution_cost))

col3.metric("Revenue after distribution", sar(net_revenue))

col4.metric("Effective cost rate", f"{effective_rate:.2%}")


# Channel performance

st.subheader("Channel Performance")

display = economics[
    [
        "booking_channel",
        "bookings",
        "total_revenue",
        "cost_rate",
        "fixed_cost_per_booking",
        "distribution_cost",
        "distribution_cost_per_booking",
        "revenue_after_distribution",
    ]
].copy()

display["cost_rate"] = (
    display["cost_rate"].map("{:.2%}".format)
)

display.columns = [
    "Channel",
    "Bookings",
    "Revenue (SAR)",
    "Cost Rate",
    "Fixed Cost (SAR)",
    "Distribution Cost (SAR)",
    "Cost per Booking (SAR)",
    "Revenue after Costs (SAR)",
]

st.dataframe(display.round(2), hide_index=True)

fig = px.bar(
    economics.sort_values("distribution_cost"),
    x="distribution_cost",
    y="booking_channel",
    orientation="h",
    labels={
        "distribution_cost": "Distribution cost (SAR)",
        "booking_channel": "",
    },
    color_discrete_sequence=[COLOUR],
    title="Estimated Distribution Costs",
)

fig.update_layout(
    height=320,
    margin=dict(l=10, r=10, t=40, b=10),
)

st.plotly_chart(fig)

st.divider()


# Direct channel migration simulator

st.subheader("Direct Channel Migration")

left, right = st.columns(2)

with left:
    source = st.selectbox(
        "Source channel",
        ["Online Travel Agency", "Travel Agent"],
    )

with right:
    target = st.selectbox(
        "Target channel",
        ["Website", "Mobile App"],
    )

migration = st.slider(
    "Share of source bookings migrated (%)",
    min_value=0,
    max_value=100,
    value=25,
    step=1,
    key="migration_share",
)

left, right = st.columns(2)

with left:
    acquisition_cost = st.number_input(
        "Incremental acquisition cost per booking (SAR)",
        min_value=0.0,
        value=20.0,
        step=5.0,
        key="acquisition_cost",
    )

with right:
    implementation_cost = st.number_input(
        "One-time implementation cost (SAR)",
        min_value=0.0,
        value=0.0,
        step=100.0,
        key="implementation_cost",
    )

scenario = simulate_channel_migration(
    economics,
    source_channel=source,
    target_channel=target,
    migration_share=migration / 100,
    acquisition_cost_per_booking=acquisition_cost,
    implementation_cost=implementation_cost,
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Migrated bookings",
    f"{scenario['migrated_bookings']:,}",
)

col2.metric(
    "Gross savings",
    sar(scenario["gross_distribution_savings"]),
)

col3.metric(
    "Net savings",
    sar(scenario["net_savings"]),
)

break_even = scenario["break_even_acquisition_cost"]

col4.metric(
    "Break-even acquisition cost",
    sar(break_even) if break_even is not None else "N/A",
)


# Baseline versus scenario

comparison = pd.DataFrame({
    "Metric": [
        "Source channel bookings",
        "Target channel bookings",
        "Booking revenue (SAR)",
        "Distribution costs (SAR)",
        "Acquisition costs (SAR)",
        "Implementation costs (SAR)",
        "Revenue after modelled costs (SAR)",
    ],
    "Baseline": [
        scenario["source_bookings"],
        int(
            economics.loc[
                economics["booking_channel"] == target,
                "bookings"
            ].iloc[0]
        ),
        total_revenue,
        scenario["baseline_distribution_cost"],
        0,
        0,
        scenario["baseline_revenue_after_costs"],
    ],
    "Scenario": [
        scenario["remaining_source_bookings"],
        scenario["projected_target_bookings"],
        total_revenue,
        scenario["projected_distribution_cost"],
        scenario["additional_acquisition_cost"],
        scenario["implementation_cost"],
        scenario["projected_revenue_after_costs"],
    ],
})

comparison["Change"] = (
    comparison["Scenario"] - comparison["Baseline"]
)

st.dataframe(comparison.round(2), hide_index=True)


# Scenario outcome

if scenario["migrated_bookings"] == 0:
    st.info("No bookings are migrated in this scenario.")

elif scenario["net_savings"] > 0:
    st.success(
        f"Estimated net savings: {sar(scenario['net_savings'])}."
    )

elif scenario["net_savings"] < 0:
    st.warning(
        f"Estimated additional cost: "
        f"{sar(abs(scenario['net_savings']))}."
    )

else:
    st.info("The scenario breaks even.")


# Sensitivity analysis

st.subheader("Migration Sensitivity")

sensitivity = []

for share in range(0, 101, 5):

    result = simulate_channel_migration(
        economics,
        source_channel=source,
        target_channel=target,
        migration_share=share / 100,
        acquisition_cost_per_booking=acquisition_cost,
        implementation_cost=implementation_cost,
    )

    sensitivity.append({
        "migration": share,
        "net_savings": result["net_savings"],
    })

sensitivity = pd.DataFrame(sensitivity)

fig = px.line(
    sensitivity,
    x="migration",
    y="net_savings",
    markers=True,
    labels={
        "migration": "Source bookings migrated (%)",
        "net_savings": "Net savings (SAR)",
    },
)

fig.update_traces(line_color=COLOUR)

fig.add_hline(
    y=0,
    line_dash="dash",
    line_color="#667085",
)

fig.update_layout(height=350)

st.plotly_chart(fig)

with st.expander("Model methodology and limitations"):
    st.markdown("""
- Distribution costs include percentage-based fees
  and configurable fixed costs per booking.
- Migrated bookings retain the source channel's
  average booking value.
- Total booking volume and revenue remain unchanged.
- Incremental acquisition expenses are additional to
  baseline distribution costs.
- Implementation expenses apply only when at least
  one booking is migrated.
- Revenue after modelled costs is not airline profit.
- Results are illustrative scenarios, not forecasts.
""")
PYcat > pages/02_Distribution_Economics.py <<'PY'
import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import load_bookings
from src.distribution_economics import (
    DEFAULT_COST_RATES,
    calculate_channel_economics,
    simulate_channel_migration,
)


st.set_page_config(
    page_title="Distribution Economics | AeroIntel",
    layout="wide",
)

COLOUR = "#355C8C"


@st.cache_data
def get_data():
    return load_bookings()


def sar(value):
    return f"SAR {value:,.2f}"


df = get_data()

st.title("Distribution Economics")
st.caption("Channel cost of sale and direct distribution strategy")
st.caption("January–December 2025 | Synthetic booking data")


# Distribution cost assumptions

cost_rates = {}
fixed_costs = {}

with st.expander("Distribution cost assumptions"):

    st.caption(
        "Illustrative cost assumptions, not actual airline rates."
    )

    for channel, default_rate in DEFAULT_COST_RATES.items():

        left, right = st.columns(2)

        with left:
            rate = st.number_input(
                f"{channel} — Cost rate (%)",
                min_value=0.0,
                max_value=100.0,
                value=default_rate * 100,
                step=0.5,
                key=f"rate_{channel}",
            )

        with right:
            fee = st.number_input(
                f"{channel} — Fixed cost per booking (SAR)",
                min_value=0.0,
                value=0.0,
                step=1.0,
                key=f"fee_{channel}",
            )

        cost_rates[channel] = rate / 100
        fixed_costs[channel] = fee


economics = calculate_channel_economics(
    df,
    cost_rates,
    fixed_costs,
)

total_revenue = economics["total_revenue"].sum()

distribution_cost = economics["distribution_cost"].sum()

net_revenue = economics[
    "revenue_after_distribution"
].sum()

effective_rate = (
    distribution_cost / total_revenue
    if total_revenue else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Booking revenue", sar(total_revenue))

col2.metric("Distribution costs", sar(distribution_cost))

col3.metric("Revenue after distribution", sar(net_revenue))

col4.metric("Effective cost rate", f"{effective_rate:.2%}")


# Channel performance

st.subheader("Channel Performance")

display = economics[
    [
        "booking_channel",
        "bookings",
        "total_revenue",
        "cost_rate",
        "fixed_cost_per_booking",
        "distribution_cost",
        "distribution_cost_per_booking",
        "revenue_after_distribution",
    ]
].copy()

display["cost_rate"] = (
    display["cost_rate"].map("{:.2%}".format)
)

display.columns = [
    "Channel",
    "Bookings",
    "Revenue (SAR)",
    "Cost Rate",
    "Fixed Cost (SAR)",
    "Distribution Cost (SAR)",
    "Cost per Booking (SAR)",
    "Revenue after Costs (SAR)",
]

st.dataframe(display.round(2), hide_index=True)

fig = px.bar(
    economics.sort_values("distribution_cost"),
    x="distribution_cost",
    y="booking_channel",
    orientation="h",
    labels={
        "distribution_cost": "Distribution cost (SAR)",
        "booking_channel": "",
    },
    color_discrete_sequence=[COLOUR],
    title="Estimated Distribution Costs",
)

fig.update_layout(
    height=320,
    margin=dict(l=10, r=10, t=40, b=10),
)

st.plotly_chart(fig)

st.divider()


# Direct channel migration simulator

st.subheader("Direct Channel Migration")

left, right = st.columns(2)

with left:
    source = st.selectbox(
        "Source channel",
        ["Online Travel Agency", "Travel Agent"],
    )

with right:
    target = st.selectbox(
        "Target channel",
        ["Website", "Mobile App"],
    )

migration = st.slider(
    "Share of source bookings migrated (%)",
    min_value=0,
    max_value=100,
    value=25,
    step=1,
    key="migration_share",
)

left, right = st.columns(2)

with left:
    acquisition_cost = st.number_input(
        "Incremental acquisition cost per booking (SAR)",
        min_value=0.0,
        value=20.0,
        step=5.0,
        key="acquisition_cost",
    )

with right:
    implementation_cost = st.number_input(
        "One-time implementation cost (SAR)",
        min_value=0.0,
        value=0.0,
        step=100.0,
        key="implementation_cost",
    )

scenario = simulate_channel_migration(
    economics,
    source_channel=source,
    target_channel=target,
    migration_share=migration / 100,
    acquisition_cost_per_booking=acquisition_cost,
    implementation_cost=implementation_cost,
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Migrated bookings",
    f"{scenario['migrated_bookings']:,}",
)

col2.metric(
    "Gross savings",
    sar(scenario["gross_distribution_savings"]),
)

col3.metric(
    "Net savings",
    sar(scenario["net_savings"]),
)

break_even = scenario["break_even_acquisition_cost"]

col4.metric(
    "Break-even acquisition cost",
    sar(break_even) if break_even is not None else "N/A",
)


# Baseline versus scenario

comparison = pd.DataFrame({
    "Metric": [
        "Source channel bookings",
        "Target channel bookings",
        "Booking revenue (SAR)",
        "Distribution costs (SAR)",
        "Acquisition costs (SAR)",
        "Implementation costs (SAR)",
        "Revenue after modelled costs (SAR)",
    ],
    "Baseline": [
        scenario["source_bookings"],
        int(
            economics.loc[
                economics["booking_channel"] == target,
                "bookings"
            ].iloc[0]
        ),
        total_revenue,
        scenario["baseline_distribution_cost"],
        0,
        0,
        scenario["baseline_revenue_after_costs"],
    ],
    "Scenario": [
        scenario["remaining_source_bookings"],
        scenario["projected_target_bookings"],
        total_revenue,
        scenario["projected_distribution_cost"],
        scenario["additional_acquisition_cost"],
        scenario["implementation_cost"],
        scenario["projected_revenue_after_costs"],
    ],
})

comparison["Change"] = (
    comparison["Scenario"] - comparison["Baseline"]
)

st.dataframe(comparison.round(2), hide_index=True)


# Scenario outcome

if scenario["migrated_bookings"] == 0:
    st.info("No bookings are migrated in this scenario.")

elif scenario["net_savings"] > 0:
    st.success(
        f"Estimated net savings: {sar(scenario['net_savings'])}."
    )

elif scenario["net_savings"] < 0:
    st.warning(
        f"Estimated additional cost: "
        f"{sar(abs(scenario['net_savings']))}."
    )

else:
    st.info("The scenario breaks even.")


# Sensitivity analysis

st.subheader("Migration Sensitivity")

sensitivity = []

for share in range(0, 101, 5):

    result = simulate_channel_migration(
        economics,
        source_channel=source,
        target_channel=target,
        migration_share=share / 100,
        acquisition_cost_per_booking=acquisition_cost,
        implementation_cost=implementation_cost,
    )

    sensitivity.append({
        "migration": share,
        "net_savings": result["net_savings"],
    })

sensitivity = pd.DataFrame(sensitivity)

fig = px.line(
    sensitivity,
    x="migration",
    y="net_savings",
    markers=True,
    labels={
        "migration": "Source bookings migrated (%)",
        "net_savings": "Net savings (SAR)",
    },
)

fig.update_traces(line_color=COLOUR)

fig.add_hline(
    y=0,
    line_dash="dash",
    line_color="#667085",
)

fig.update_layout(height=350)

st.plotly_chart(fig)

with st.expander("Model methodology and limitations"):
    st.markdown("""
- Distribution costs include percentage-based fees
  and configurable fixed costs per booking.
- Migrated bookings retain the source channel's
  average booking value.
- Total booking volume and revenue remain unchanged.
- Incremental acquisition expenses are additional to
  baseline distribution costs.
- Implementation expenses apply only when at least
  one booking is migrated.
- Revenue after modelled costs is not airline profit.
- Results are illustrative scenarios, not forecasts.
""")
