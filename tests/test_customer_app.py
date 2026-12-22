from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.data_loader import load_bookings


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"

CUSTOMER_PAGE = "pages/01_Customer_Intelligence.py"


def open_customer_page():
    app = AppTest.from_file(
        APP_PATH,
        default_timeout=30,
    ).run()

    app.switch_page(CUSTOMER_PAGE).run()

    return app


def get_metric(app, label):
    return next(
        metric for metric in app.metric
        if metric.label == label
    )


def test_customer_page_loads():
    app = open_customer_page()

    assert not app.exception

    assert get_metric(
        app, "Unique customers"
    ).value == "249"

    assert get_metric(
        app, "Repeat customer share"
    ).value == "61.0%"


def test_champions_filter():
    app = open_customer_page()

    app.multiselect[0].set_value(
        ["Champions"]
    ).run()

    assert not app.exception

    customer_table = app.dataframe[-1].value

    assert len(customer_table) == 25
    assert set(customer_table["Segment"]) == {"Champions"}


def test_customer_analysis_date():
    app = open_customer_page()

    cutoff = date(2025, 7, 1)

    app.date_input[0].set_value(cutoff).run()

    assert not app.exception

    bookings = load_bookings()

    expected = bookings[
        bookings["booking_date"].dt.date < cutoff
    ]["customer_id"].nunique()

    assert get_metric(
        app, "Unique customers"
    ).value == f"{expected:,}"
