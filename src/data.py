"""Data loading and filtering for the Sales Insights app."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

DELIVERED = "Delivered"
CANCELLED = "Cancelled"
STATUSES = [DELIVERED, CANCELLED]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def load_orders(path: str | Path | None = None) -> pd.DataFrame:
    """Load the prepared order fact table and add derived fields."""
    source = Path(path) if path else DATA_DIR / "orders.csv"
    df = pd.read_csv(source, parse_dates=["orderDate"])
    return add_derived_fields(df)


def add_derived_fields(df: pd.DataFrame) -> pd.DataFrame:
    """Add the date and revenue helper columns used by the measures."""
    out = df.copy()
    out["orderDate"] = pd.to_datetime(out["orderDate"])
    out["month"] = out["orderDate"].dt.strftime("%Y-%m")
    out["month_label"] = out["orderDate"].dt.strftime("%b %Y")
    out["weekday_no"] = out["orderDate"].dt.weekday  # Monday = 0
    out["weekday"] = out["orderDate"].dt.strftime("%a")
    out["is_delivered"] = out["delivery_status"].eq(DELIVERED)
    out["is_cancelled"] = out["delivery_status"].eq(CANCELLED)
    # Row-level helpers keep every aggregation identical to the DAX measures.
    out["net_revenue_row"] = out["revenue"].where(out["is_delivered"], 0.0)
    out["cancelled_revenue_row"] = out["revenue"].where(out["is_cancelled"], 0.0)
    return out


def filter_orders(
    df: pd.DataFrame,
    *,
    start_date,
    end_date,
    restaurants: list[str],
    restaurant_types: list[str],
    payment_methods: list[str],
    statuses: list[str],
    member_types: list[str],
    food_types: list[str],
) -> pd.DataFrame:
    """Apply the sidebar selections. Empty multi-selects mean no rows."""
    mask = df["orderDate"].dt.date.between(start_date, end_date)

    selections = [
        ("Restaurant_Name", restaurants),
        ("Restaurant_Type", restaurant_types),
        ("payment_method", payment_methods),
        ("delivery_status", statuses),
        ("member_Type", member_types),
        ("Food_Type", food_types),
    ]
    for column, values in selections:
        if not values:
            return df.iloc[0:0].copy()
        mask &= df[column].isin(values)

    return df.loc[mask].copy()
