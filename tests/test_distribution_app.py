from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"

DISTRIBUTION_PAGE = "pages/02_Distribution_Economics.py"


def open_distribution_page():
    app = AppTest.from_file(
        APP_PATH,
        default_timeout=30,
    ).run()

    app.switch_page(DISTRIBUTION_PAGE).run()

    return app


def get_metric(app, label):
    return next(
        metric for metric in app.metric
        if metric.label == label
    )


def test_distribution_page_loads():
    app = open_distribution_page()

    assert not app.exception

    assert get_metric(
        app, "Booking revenue"
    ).value == "SAR 548,404.00"

    assert get_metric(
        app, "Migrated bookings"
    ).value == "22"

    assert get_metric(
        app, "Net savings"
    ).value == "SAR 1,514.31"


def test_zero_migration():
    app = open_distribution_page()

    app.slider(
        key="migration_share"
    ).set_value(0).run()

    assert not app.exception

    assert get_metric(
        app, "Migrated bookings"
    ).value == "0"

    assert get_metric(
        app, "Net savings"
    ).value == "SAR 0.00"


def test_higher_acquisition_cost():
    app = open_distribution_page()

    app.number_input(
        key="acquisition_cost"
    ).set_value(100.0).run()

    assert not app.exception

    assert get_metric(
        app, "Net savings"
    ).value == "SAR -245.69"
