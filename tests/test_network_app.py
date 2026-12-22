from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"

NETWORK_PAGE = "pages/03_Network_Economics.py"


def open_network_page():
    app = AppTest.from_file(
        APP_PATH,
        default_timeout=30,
    ).run()

    app.switch_page(NETWORK_PAGE).run()

    return app


def get_metric(app, label):
    return next(
        metric for metric in app.metric
        if metric.label == label
    )


def test_network_page_loads():
    app = open_network_page()

    assert not app.exception

    assert get_metric(
        app, "Route contribution"
    ).value == "SAR 1,360,800.00"

    assert get_metric(
        app, "Scenario load factor"
    ).value == "80.0%"


def test_fare_increase():
    app = open_network_page()

    app.number_input(
        key="fare_RUH-DXB"
    ).set_value(520.0).run()

    assert not app.exception

    assert get_metric(
        app, "Route contribution"
    ).value == "SAR 2,224,800.00"


def test_fuel_cost_increase():
    app = open_network_page()

    app.number_input(
        key="fuel_RUH-DXB"
    ).set_value(19000.0).run()

    assert not app.exception

    assert get_metric(
        app, "Route contribution"
    ).value == "SAR 1,300,800.00"


def test_capacity_constraint():
    app = open_network_page()

    app.number_input(
        key="seats_RUH-DXB"
    ).set_value(100).run()

    assert not app.exception

    assert get_metric(
        app, "Unserved demand"
    ).value == "2,640"

    assert get_metric(
        app, "Scenario load factor"
    ).value == "100.0%"


def test_scenario_unit_economics():
    app = open_network_page()

    assert not app.exception

    assert get_metric(
        app, "Scenario RASK"
    ).value == "0.4644 SAR"

    assert get_metric(
        app, "Scenario CASK"
    ).value == "0.3195 SAR"

    assert get_metric(
        app, "RASK - CASK"
    ).value == "0.1448 SAR"

    assert get_metric(
        app, "Passenger yield"
    ).value == "0.4828 SAR"
