from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest


def get_metric(app, label):
    return next(
        metric for metric in app.metric
        if metric.label == label
    )


def test_dashboard_loads():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py").run(timeout=30)

    assert not app.exception
    assert get_metric(app, "Bookings").value == "500"

    assert (
        get_metric(app, "Booking revenue").value
        == "SAR 548,404.00"
    )


def test_route_filter():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py").run(timeout=30)

    app.multiselect[1].set_value(["JED-CAI"]).run()

    assert not app.exception
    assert get_metric(app, "Bookings").value == "57"

    assert (
        get_metric(app, "Booking revenue").value
        == "SAR 64,781.00"
    )


def test_channel_filter():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py").run(timeout=30)

    app.multiselect[2].set_value(["Website"]).run()

    assert not app.exception
    assert get_metric(app, "Bookings").value == "202"


def test_period_filter():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py").run(timeout=30)

    app.date_input[0].set_value(
        (date(2025, 7, 1), date(2025, 7, 31))
    ).run()

    assert not app.exception

    assert (
        get_metric(app, "Bookings").value != "500"
    )


def test_clearing_filters_restores_baseline():
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py"
    ).run(timeout=30)

    app.multiselect[1].set_value(["JED-CAI"]).run()

    assert get_metric(app, "Bookings").value == "57"

    app.multiselect[1].set_value([]).run()

    assert not app.exception
    assert get_metric(app, "Bookings").value == "500"
