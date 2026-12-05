"""Parity tests against the values produced by the Power BI semantic model."""

from __future__ import annotations

import pandas as pd
import pytest

from src.data import filter_orders, load_orders
from src.metrics import (
    compute_kpis,
    customer_summary,
    food_summary,
    monthly_summary,
    payment_summary,
    restaurant_summary,
    weekday_summary,
)


@pytest.fixture(scope="module")
def orders() -> pd.DataFrame:
    return load_orders()


def test_kpis_match_power_bi(orders: pd.DataFrame) -> None:
    kpis = compute_kpis(orders)

    assert kpis["total_orders"] == 2_746
    assert kpis["total_units"] == 15_103
    assert kpis["total_revenue"] == pytest.approx(2_867_100)
    assert kpis["net_revenue"] == pytest.approx(2_697_030)
    assert kpis["delivered_orders"] == 2_588
    assert kpis["cancelled_orders"] == 158
    assert kpis["cancelled_revenue"] == pytest.approx(170_070)
    assert kpis["cancellation_rate"] == pytest.approx(158 / 2_746)
    assert kpis["net_aov"] == pytest.approx(2_697_030 / 2_588)


def test_monthly_insight_matches_power_bi(orders: pd.DataFrame) -> None:
    monthly = monthly_summary(orders).set_index("month")

    assert monthly.loc["2024-03", "net_revenue"] == pytest.approx(807_570)
    assert monthly.loc["2024-04", "net_revenue"] == pytest.approx(523_670)
    change = monthly.loc["2024-04", "net_revenue"] / monthly.loc["2024-03", "net_revenue"] - 1
    assert change == pytest.approx(-0.3516, abs=0.001)


def test_weekday_insight_matches_power_bi(orders: pd.DataFrame) -> None:
    weekday = weekday_summary(orders).set_index("weekday")

    assert weekday.loc["Mon", "net_revenue"] == pytest.approx(531_190)
    assert weekday.loc["Wed", "net_revenue"] == pytest.approx(274_690)
    ratio = weekday.loc["Mon", "net_revenue"] / weekday.loc["Wed", "net_revenue"]
    assert ratio == pytest.approx(1.9338, abs=0.001)


def test_payment_insight_matches_power_bi(orders: pd.DataFrame) -> None:
    payment = payment_summary(orders).set_index("payment_method")

    assert payment.loc["UPI", "share_of_net"] == pytest.approx(0.62508, abs=0.0001)
    assert payment.loc["Card", "cancellation_rate"] == pytest.approx(
        0.075812, abs=0.0001
    )


def test_restaurant_insights_match_power_bi(orders: pd.DataFrame) -> None:
    restaurants = restaurant_summary(orders).set_index("Restaurant_Name")

    assert restaurants.loc["Bukhara", "delivered_orders"] == 711
    assert restaurants.loc["Bukhara", "delivered_orders"] == restaurants[
        "delivered_orders"
    ].max()
    assert restaurants.loc["Bukhara", "net_aov"] == restaurants["net_aov"].min()

    cancelled_share = (
        restaurants.loc["Saravana Bhavan", "cancelled_revenue"]
        / restaurants["cancelled_revenue"].sum()
    )
    assert cancelled_share == pytest.approx(0.492268, abs=0.0001)


def test_customer_and_menu_insights(orders: pd.DataFrame) -> None:
    customers = customer_summary(orders)
    assert len(customers) == 30
    top_two_share = customers.head(2)["net_revenue"].sum() / customers[
        "net_revenue"
    ].sum()
    assert top_two_share == pytest.approx(0.317434, abs=0.0001)

    food = food_summary(orders)
    assert len(food) == 23
    assert food.iloc[0]["Food_Name"] == "Samosa"
    assert food["units"].sum() == 15_103


def test_filters_follow_allselected_semantics(orders: pd.DataFrame) -> None:
    base = dict(
        start_date=orders["orderDate"].min().date(),
        end_date=orders["orderDate"].max().date(),
        restaurants=sorted(orders["Restaurant_Name"].unique()),
        restaurant_types=sorted(orders["Restaurant_Type"].unique()),
        payment_methods=sorted(orders["payment_method"].unique()),
        statuses=["Delivered", "Cancelled"],
        member_types=sorted(orders["member_Type"].unique()),
        food_types=sorted(orders["Food_Type"].unique()),
    )

    assert len(filter_orders(orders, **base)) == 2_746

    bukhara = filter_orders(orders, **{**base, "restaurants": ["Bukhara"]})
    assert len(bukhara) == 749
    assert bukhara["Restaurant_Name"].nunique() == 1

    cancelled = filter_orders(orders, **{**base, "statuses": ["Cancelled"]})
    assert compute_kpis(cancelled)["net_revenue"] == 0
    assert compute_kpis(cancelled)["cancellation_rate"] == 1

    assert len(filter_orders(orders, **{**base, "restaurants": []})) == 0
