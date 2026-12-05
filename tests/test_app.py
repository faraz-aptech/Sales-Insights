"""Smoke test that the Streamlit app renders without exceptions."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_app_renders() -> None:
    app = AppTest.from_file(str(APP), default_timeout=60).run()

    assert not app.exception
    assert len(app.tabs) == 4
    assert len(app.dataframe) == 3  # restaurant scorecard, customer table, order table
    assert len(app.slider) == 2  # customers shown + menu items shown
