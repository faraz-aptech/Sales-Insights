"""Plain-language insight lines derived from the filtered data."""

from __future__ import annotations

import pandas as pd

from .formatting import inr, pct


def monthly_insight(summary: pd.DataFrame) -> str:
    if summary.empty:
        return "No orders match the current filters."
    if len(summary) == 1:
        row = summary.iloc[0]
        return f"Net revenue in {row['month_label']} was {inr(row['net_revenue'])}."

    peak = summary.loc[summary["net_revenue"].idxmax()]
    last, previous = summary.iloc[-1], summary.iloc[-2]
    if previous["net_revenue"] > 0:
        change = last["net_revenue"] / previous["net_revenue"] - 1
        direction = "lower" if change < 0 else "higher"
        return (
            f"Net revenue peaked in {peak['month_label']} at "
            f"{inr(peak['net_revenue'])}; {last['month_label']} is "
            f"{abs(change):.0%} {direction} than {previous['month_label']}."
        )
    return f"Net revenue peaked in {peak['month_label']} at {inr(peak['net_revenue'])}."


def weekday_insight(summary: pd.DataFrame) -> str:
    if summary.empty or summary["net_revenue"].sum() <= 0:
        return "No delivered revenue for the current selection."

    top = summary.loc[summary["net_revenue"].idxmax()]
    positive = summary[summary["net_revenue"] > 0]
    bottom = positive.loc[positive["net_revenue"].idxmin()]
    if bottom["net_revenue"] <= 0 or top["weekday"] == bottom["weekday"]:
        return f"{top['weekday']} leads with {inr(top['net_revenue'])} in net revenue."

    ratio = top["net_revenue"] / bottom["net_revenue"]
    return (
        f"{top['weekday']} earns {ratio:.1f}× what {bottom['weekday']} does "
        f"({inr(top['net_revenue'])} vs {inr(bottom['net_revenue'])})."
    )


def payment_insight(summary: pd.DataFrame) -> str:
    if summary.empty:
        return "No payment data for the current selection."

    top = summary.loc[summary["share_of_net"].idxmax()]
    eligible = summary[summary["total_orders"] >= 10]
    pool = eligible if not eligible.empty else summary
    worst = pool.loc[pool["cancellation_rate"].idxmax()]

    if worst["cancellation_rate"] <= 0:
        return (
            f"{top['payment_method']} brings in {pct(top['share_of_net'])} of net "
            "revenue; no cancellations were recorded in this selection."
        )
    return (
        f"{top['payment_method']} brings in {pct(top['share_of_net'])} of net "
        f"revenue; {worst['payment_method']} orders cancel most often "
        f"({pct(worst['cancellation_rate'])})."
    )


def customer_insight(summary: pd.DataFrame) -> str:
    if summary.empty:
        return "No customers match the current filters."

    total_net = summary["net_revenue"].sum()
    if total_net <= 0:
        return "No delivered revenue for the current selection."

    top = summary.head(2)
    if len(top) >= 2:
        share = top["net_revenue"].sum() / total_net
        return (
            f"{top.iloc[0]['customer_name']} and {top.iloc[1]['customer_name']} "
            f"bring in {pct(share)} of net revenue, out of {len(summary)} customers."
        )
    return (
        f"{top.iloc[0]['customer_name']} leads with "
        f"{pct(top.iloc[0]['share_of_net'])} of net revenue."
    )


def restaurant_insight(summary: pd.DataFrame) -> str:
    if summary.empty:
        return "No restaurants match the current filters."

    most = summary.loc[summary["delivered_orders"].idxmax()]
    pool = summary[summary["delivered_orders"] > 0]
    if pool.empty:
        return f"{most['Restaurant_Name']} has the most orders in this selection."

    lowest = pool.loc[pool["net_aov"].idxmin()]
    if most["Restaurant_Name"] == lowest["Restaurant_Name"]:
        return (
            f"{most['Restaurant_Name']} has the most delivered orders "
            f"({int(most['delivered_orders']):,}) and the lowest net AOV "
            f"({inr(lowest['net_aov'])})."
        )
    return (
        f"{most['Restaurant_Name']} has the most delivered orders "
        f"({int(most['delivered_orders']):,}), while "
        f"{lowest['Restaurant_Name']} has the lowest net AOV "
        f"({inr(lowest['net_aov'])})."
    )


def cancelled_insight(summary: pd.DataFrame) -> str:
    if summary.empty or summary["cancelled_revenue"].sum() <= 0:
        return "No cancelled revenue in the current selection."

    total = summary["cancelled_revenue"].sum()
    top = summary.loc[summary["cancelled_revenue"].idxmax()]
    share = top["cancelled_revenue"] / total
    return (
        f"{top['Restaurant_Name']} accounts for {pct(share)} of cancelled "
        f"revenue ({inr(top['cancelled_revenue'])})."
    )


def food_insight(summary: pd.DataFrame) -> str:
    if summary.empty:
        return "No menu items match the current filters."

    top = summary.iloc[0]
    return (
        f"{top['Food_Name']} is the most ordered item with "
        f"{int(top['units']):,} units ({pct(top['share_of_units'])} of all units)."
    )


def food_type_insight(summary: pd.DataFrame) -> str:
    if summary.empty:
        return "No food categories match the current filters."

    top = summary.iloc[0]
    return (
        f"{top['Food_Type']} leads the menu with "
        f"{pct(top['share_of_units'])} of units sold."
    )
