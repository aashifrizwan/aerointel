import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import load_bookings
from src.customer_intelligence import (
    calculate_rfm,
    segment_performance,
    customer_kpis,
)


st.set_page_config(
    page_title="Customer Intelligence | AeroIntel",
    layout="wide",
)

COLOUR = "#355C8C"


@st.cache_data
def get_data():
    return load_bookings()


df = get_data()

st.title("Customer Intelligence")
st.caption("Customer segmentation and historical booking behaviour")

st.sidebar.header("Analysis settings")

first_date = (
    df["booking_date"].min() + pd.Timedelta(days=1)
).date()

last_date = (
    df["booking_date"].max() + pd.Timedelta(days=1)
).date()

as_of = st.sidebar.date_input(
    "Analysis date",
    value=last_date,
    min_value=first_date,
    max_value=last_date,
)

rfm = calculate_rfm(df, as_of=as_of)
summary = segment_performance(rfm)
kpis = customer_kpis(rfm)

st.caption(
    f"Booking history before {as_of:%d %b %Y}"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Unique customers",
    f"{kpis['customers']:,}",
)

col2.metric(
    "Repeat customer share",
    f"{kpis['repeat_customer_rate']:.1%}",
)

col3.metric(
    "Revenue per customer",
    f"SAR {kpis['average_customer_value']:,.2f}",
)

col4.metric(
    "Bookings per customer",
    f"{kpis['average_booking_frequency']:.2f}",
)

st.divider()

st.subheader("Segment Performance")

left, right = st.columns(2)

with left:
    fig = px.bar(
        summary.sort_values("customers"),
        x="customers",
        y="segment",
        orientation="h",
        title="Customers by Segment",
        labels={
            "customers": "Customers",
            "segment": "",
        },
        color_discrete_sequence=[COLOUR],
    )

    fig.update_layout(
        height=330,
        margin=dict(l=10, r=10, t=50, b=10),
    )

    st.plotly_chart(fig)

with right:
    fig = px.bar(
        summary.sort_values("revenue"),
        x="revenue",
        y="segment",
        orientation="h",
        title="Historical Revenue by Segment",
        labels={
            "revenue": "Booking revenue (SAR)",
            "segment": "",
        },
        color_discrete_sequence=["#53738F"],
    )

    fig.update_layout(
        height=330,
        margin=dict(l=10, r=10, t=50, b=10),
    )

    st.plotly_chart(fig)

display_summary = summary[
    [
        "segment",
        "customers",
        "bookings",
        "revenue",
        "average_customer_value",
        "customer_share",
        "revenue_share",
    ]
].copy()

for column in ["customer_share", "revenue_share"]:
    display_summary[column] = (
        display_summary[column].map("{:.1%}".format)
    )

display_summary.columns = [
    "Segment",
    "Customers",
    "Bookings",
    "Revenue (SAR)",
    "Avg. Customer Value (SAR)",
    "Customer Share",
    "Revenue Share",
]

st.dataframe(
    display_summary.round(2),
    hide_index=True,
)

st.divider()

st.subheader("Customer Portfolio")

selected_segments = st.multiselect(
    "Customer segments",
    options=sorted(rfm["segment"].unique()),
    placeholder="All segments",
)

filtered = rfm.copy()

if selected_segments:
    filtered = filtered[
        filtered["segment"].isin(selected_segments)
    ]

st.caption(f"{len(filtered):,} customers selected")

fig = px.scatter(
    filtered,
    x="recency",
    y="monetary",
    color="segment",
    size="frequency",
    hover_name="customer_id",
    labels={
        "recency": "Days since last booking",
        "monetary": "Historical revenue (SAR)",
        "segment": "Segment",
        "frequency": "Bookings",
    },
    title="Customer Recency and Historical Value",
)

fig.update_layout(height=400)

st.plotly_chart(fig)

customer_table = filtered[
    [
        "customer_id",
        "segment",
        "recency",
        "frequency",
        "monetary",
        "ancillary_revenue",
        "last_booking",
    ]
].copy()

st.dataframe(
    customer_table.rename(columns={
        "customer_id": "Customer ID",
        "segment": "Segment",
        "recency": "Recency (days)",
        "frequency": "Bookings",
        "monetary": "Revenue (SAR)",
        "ancillary_revenue": "Ancillary Revenue (SAR)",
        "last_booking": "Last Booking",
    }),
    hide_index=True,
)

st.download_button(
    "Export customer segments",
    data=customer_table.to_csv(index=False),
    file_name="aerointel_customer_segments.csv",
    mime="text/csv",
)

with st.expander("Segmentation methodology"):
    st.markdown("""
- **Recency:** Days since the most recent observed booking.
- **Frequency:** Distinct historical bookings.
- **Monetary:** Historical booking revenue.
- **Champions:** Recent frequent customers with revenue
  at or above the customer portfolio's 75th percentile.

Segmentation thresholds are illustrative business rules.
All data is synthetic. Historical customer value is not
predicted lifetime value or profit.
""")
