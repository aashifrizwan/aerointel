from datetime import timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import load_bookings
from src.commercial_metrics import (
    calculate_kpis,
    route_performance,
    channel_performance,
    monthly_performance,
)


st.set_page_config(
    page_title="AeroIntel | Commercial Intelligence",
    page_icon="✈️",
    layout="wide",
)

CHART_COLOUR = "#38BDF8"


@st.cache_data
def get_data():
    return load_bookings()


def sar(value):
    return f"SAR {value:,.2f}"


def percentage(value):
    return f"{value:.1%}"


def growth(current, previous):
    if previous is None or previous == 0:
        return None

    return f"{(current - previous) / previous:+.1%}"


try:
    df = get_data()
except (ValueError, OSError) as error:
    st.error(f"Dataset validation failed: {error}")
    st.stop()


# --------------------------------------------------
# Sidebar and commercial filters
# --------------------------------------------------

st.sidebar.title("AeroIntel")
st.sidebar.caption("Commercial Intelligence Platform")
st.sidebar.divider()

st.sidebar.subheader("Commercial filters")

min_date = df["booking_date"].min().date()
max_date = df["booking_date"].max().date()

date_range = st.sidebar.date_input(
    "Booking date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if len(date_range) != 2:
    st.info("Select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

origins = sorted(df["origin"].unique())

selected_origins = st.sidebar.multiselect(
    "Origin airport",
    origins,
    default=origins,
)

market_data = df[
    df["origin"].isin(selected_origins)
]

routes = sorted(market_data["route"].unique())

selected_routes = st.sidebar.multiselect(
    "Directional route",
    routes,
    default=routes,
)

channels = sorted(df["booking_channel"].unique())

selected_channels = st.sidebar.multiselect(
    "Booking channel",
    channels,
    default=channels,
)

scope = df[
    df["origin"].isin(selected_origins)
    & df["route"].isin(selected_routes)
    & df["booking_channel"].isin(selected_channels)
]

filtered = scope[
    scope["booking_date"].dt.date.between(
        start_date, end_date
    )
].copy()

st.sidebar.divider()
st.sidebar.caption("Dataset: Synthetic airline bookings")
st.sidebar.caption("Version: 0.1.0 — Development")


# --------------------------------------------------
# Previous-period comparison
# --------------------------------------------------

period_length = (end_date - start_date).days + 1

previous_end = start_date - timedelta(days=1)
previous_start = start_date - timedelta(days=period_length)

previous_kpis = None

if previous_start >= min_date:
    previous_data = scope[
        scope["booking_date"].dt.date.between(
            previous_start,
            previous_end,
        )
    ]

    previous_kpis = calculate_kpis(previous_data)


# --------------------------------------------------
# Commercial overview
# --------------------------------------------------

st.title("AeroIntel")
st.caption("Airline Commercial Intelligence Platform")

st.header("Commercial Performance")

st.caption(
    f"Booking period: {start_date:%d %b %Y} "
    f"– {end_date:%d %b %Y}"
)

st.info(
    "This application uses fictional airline data "
    "for educational and portfolio purposes."
)

if filtered.empty:
    st.warning("No bookings match the selected filters.")
    st.stop()

kpis = calculate_kpis(filtered)

if previous_kpis is not None:
    st.caption(
        f"Comparison: {previous_start:%d %b %Y} "
        f"– {previous_end:%d %b %Y}"
    )
else:
    st.caption(
        "Previous-period comparison unavailable: "
        "insufficient historical coverage."
    )


def metric_growth(key):
    if previous_kpis is None:
        return None

    return growth(kpis[key], previous_kpis[key])


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Booking revenue",
    sar(kpis["total_revenue"]),
    delta=metric_growth("total_revenue"),
)

col2.metric(
    "Bookings",
    f"{kpis['bookings']:,}",
    delta=metric_growth("bookings"),
)

col3.metric(
    "Booked passengers",
    f"{kpis['passengers']:,}",
    delta=metric_growth("passengers"),
)

col4.metric(
    "Average booking value",
    sar(kpis["average_booking_value"]),
    delta=metric_growth("average_booking_value"),
)

col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Ancillary revenue",
    sar(kpis["ancillary_revenue"]),
)

col6.metric(
    "Ancillary per passenger",
    sar(kpis["ancillary_per_passenger"]),
)

col7.metric(
    "Direct digital booking share",
    percentage(kpis["direct_booking_share"]),
)

col8.metric(
    "Unique customers",
    f"{kpis['unique_customers']:,}",
)

st.divider()


# --------------------------------------------------
# Monthly commercial performance
# --------------------------------------------------

st.subheader("Monthly Performance")

monthly = monthly_performance(filtered)

months = pd.period_range(
    start=start_date,
    end=end_date,
    freq="M",
).astype(str)

monthly = (
    monthly.set_index("month")
    .reindex(months, fill_value=0)
    .rename_axis("month")
    .reset_index()
)

chart1, chart2 = st.columns(2)

with chart1:
    fig = px.line(
        monthly,
        x="month",
        y="total_revenue",
        markers=True,
        title="Booking Revenue by Month",
        labels={
            "month": "Booking month",
            "total_revenue": "Revenue (SAR)",
        },
    )

    fig.update_traces(line_color=CHART_COLOUR)

    st.plotly_chart(fig)

with chart2:
    fig = px.bar(
        monthly,
        x="month",
        y="bookings",
        title="Bookings by Month",
        labels={
            "month": "Booking month",
            "bookings": "Bookings",
        },
        color_discrete_sequence=[CHART_COLOUR],
    )

    st.plotly_chart(fig)

st.caption(
    "The monthly charts include only booking dates "
    "within the selected period."
)

st.divider()


# --------------------------------------------------
# Route and channel analysis
# --------------------------------------------------

route_tab, channel_tab, data_tab = st.tabs(
    [
        "Route Performance",
        "Distribution Performance",
        "Booking Records",
    ]
)

with route_tab:
    route_data = route_performance(filtered)

    fig = px.bar(
        route_data.sort_values("total_revenue"),
        x="total_revenue",
        y="route",
        orientation="h",
        title="Booking Revenue by Directional Route",
        labels={
            "total_revenue": "Revenue (SAR)",
            "route": "Route",
        },
        color_discrete_sequence=[CHART_COLOUR],
    )

    st.plotly_chart(fig)

    st.dataframe(
        route_data.round(2),
        hide_index=True,
    )

with channel_tab:
    channel_data = channel_performance(filtered)

    left, right = st.columns(2)

    with left:
        fig = px.pie(
            channel_data,
            names="booking_channel",
            values="bookings",
            hole=0.55,
            title="Booking Channel Mix",
        )

        st.plotly_chart(fig)

    with right:
        fig = px.bar(
            channel_data.sort_values("total_revenue"),
            x="total_revenue",
            y="booking_channel",
            orientation="h",
            title="Revenue by Distribution Channel",
            labels={
                "total_revenue": "Revenue (SAR)",
                "booking_channel": "Channel",
            },
            color_discrete_sequence=[CHART_COLOUR],
        )

        st.plotly_chart(fig)

    st.dataframe(
        channel_data.round(2),
        hide_index=True,
    )

with data_tab:
    st.write(f"{len(filtered):,} booking records")

    st.dataframe(
        filtered,
        hide_index=True,
    )

    st.download_button(
        "Download filtered bookings",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="aerointel_filtered_bookings.csv",
        mime="text/csv",
    )


st.divider()

st.caption(
    "AeroIntel v0.1.0 | Independent educational project | "
    "All booking and revenue data is synthetic."
)
