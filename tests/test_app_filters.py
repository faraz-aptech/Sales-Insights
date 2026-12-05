"""Interaction tests: sidebar filters must flow through every tab."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def _app() -> AppTest:
    app = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not app.exception
    return app


def test_restaurant_filter_updates_tables() -> None:
    app = _app()
    app.sidebar.multiselect[0].set_value(["Bukhara"]).run()

    assert not app.exception
    scorecard = app.dataframe[0].value
    orders = app.dataframe[-1].value
    assert len(scorecard) == 1
    assert scorecard.iloc[0]["Restaurant_Name"] == "Bukhara"
    assert len(orders) == 749
    assert set(orders["Restaurant_Name"]) == {"Bukhara"}


def test_cancelled_only_filter_has_no_net_revenue() -> None:
    app = _app()
    # Sidebar order: restaurant, cuisine, payment, status, membership, food.
    app.sidebar.multiselect[3].set_value(["Cancelled"]).run()

    assert not app.exception
    orders = app.dataframe[-1].value
    assert len(orders) == 158
    assert set(orders["delivery_status"]) == {"Cancelled"}

    hero = " ".join(m.value for m in app.markdown if m.value)
    assert "0.0%" in hero


def test_empty_selection_shows_warning() -> None:
    app = _app()
    app.sidebar.multiselect[0].set_value([]).run()

    assert not app.exception
    assert any("No orders match" in w.value for w in app.warning)
    assert len(app.dataframe) == 0
