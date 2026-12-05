"""Business measures, mirroring the Power BI semantic model's DAX definitions."""

from __future__ import annotations

import pandas as pd

from .data import WEEKDAYS

_NET = "net_revenue_row"
_CANCELLED_REV = "cancelled_revenue_row"


def compute_kpis(df: pd.DataFrame) -> dict[str, float]:
    """Overall KPIs. Definitions match the Power BI measures exactly."""
    total_orders = int(len(df))
    total_units = float(df["quantity"].sum())
    total_revenue = float(df["revenue"].sum())
    net_revenue = float(df[_NET].sum())
    cancelled_revenue = float(df[_CANCELLED_REV].sum())
    delivered_orders = int(df["is_delivered"].sum())
    cancelled_orders = int(df["is_cancelled"].sum())

    return {
        "total_orders": total_orders,
        "total_units": total_units,
        "total_revenue": total_revenue,
        "net_revenue": net_revenue,
        "cancelled_revenue": cancelled_revenue,
        "delivered_orders": delivered_orders,
        "cancelled_orders": cancelled_orders,
        "avg_order_value": total_revenue / total_orders if total_orders else 0.0,
        "net_aov": net_revenue / delivered_orders if delivered_orders else 0.0,
        "units_per_order": total_units / total_orders if total_orders else 0.0,
        "cancellation_rate": cancelled_orders / total_orders if total_orders else 0.0,
        "net_share_of_total": net_revenue / total_revenue if total_revenue else 0.0,
        "delivered_share": delivered_orders / total_orders if total_orders else 0.0,
    }


def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Net revenue, orders and AOV by calendar month."""
    columns = [
        "month",
        "month_label",
        "total_orders",
        "delivered_orders",
        "cancelled_orders",
        "total_revenue",
        "net_revenue",
        "cancelled_revenue",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    out = df.groupby(["month", "month_label"], as_index=False).agg(
        total_orders=("order_id", "count"),
        delivered_orders=("is_delivered", "sum"),
        cancelled_orders=("is_cancelled", "sum"),
        total_revenue=("revenue", "sum"),
        net_revenue=(_NET, "sum"),
        cancelled_revenue=(_CANCELLED_REV, "sum"),
    )
    out = out.sort_values("month").reset_index(drop=True)
    out["net_aov"] = _safe_divide(out["net_revenue"], out["delivered_orders"])
    out["cancellation_rate"] = _safe_divide(
        out["cancelled_orders"], out["total_orders"]
    )
    return out


def weekday_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Net revenue by weekday, Monday through Sunday."""
    columns = [
        "weekday_no",
        "weekday",
        "total_orders",
        "delivered_orders",
        "cancelled_orders",
        "net_revenue",
        "cancellation_rate",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    out = (
        df.groupby("weekday_no", as_index=False)
        .agg(
            total_orders=("order_id", "count"),
            delivered_orders=("is_delivered", "sum"),
            cancelled_orders=("is_cancelled", "sum"),
            net_revenue=(_NET, "sum"),
        )
        .set_index("weekday_no")
        .reindex(range(7), fill_value=0)
        .reset_index()
    )
    out["weekday"] = [WEEKDAYS[int(i)] for i in out["weekday_no"]]
    out["cancellation_rate"] = _safe_divide(
        out["cancelled_orders"], out["total_orders"]
    )
    return out


def payment_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue and cancellation behaviour by payment method."""
    columns = [
        "payment_method",
        "total_orders",
        "delivered_orders",
        "cancelled_orders",
        "total_revenue",
        "net_revenue",
        "share_of_net",
        "cancellation_rate",
        "net_aov",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    total_net = float(df[_NET].sum())
    out = df.groupby("payment_method", as_index=False).agg(
        total_orders=("order_id", "count"),
        delivered_orders=("is_delivered", "sum"),
        cancelled_orders=("is_cancelled", "sum"),
        total_revenue=("revenue", "sum"),
        net_revenue=(_NET, "sum"),
    )
    out["share_of_net"] = _safe_divide(out["net_revenue"], total_net)
    out["cancellation_rate"] = _safe_divide(
        out["cancelled_orders"], out["total_orders"]
    )
    out["net_aov"] = _safe_divide(out["net_revenue"], out["delivered_orders"])
    return out.sort_values("net_revenue", ascending=False).reset_index(drop=True)


def restaurant_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Delivered orders, net revenue, AOV and cancellations by restaurant."""
    columns = [
        "Restaurant_Name",
        "Restaurant_Type",
        "total_orders",
        "delivered_orders",
        "cancelled_orders",
        "total_revenue",
        "net_revenue",
        "cancelled_revenue",
        "net_aov",
        "avg_order_value",
        "share_of_net",
        "cancellation_rate",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    total_net = float(df[_NET].sum())
    out = df.groupby(
        ["Restaurant_Name", "Restaurant_Type"], as_index=False
    ).agg(
        total_orders=("order_id", "count"),
        delivered_orders=("is_delivered", "sum"),
        cancelled_orders=("is_cancelled", "sum"),
        total_revenue=("revenue", "sum"),
        net_revenue=(_NET, "sum"),
        cancelled_revenue=(_CANCELLED_REV, "sum"),
    )
    out["net_aov"] = _safe_divide(out["net_revenue"], out["delivered_orders"])
    out["avg_order_value"] = _safe_divide(
        out["total_revenue"], out["total_orders"]
    )
    out["share_of_net"] = _safe_divide(out["net_revenue"], total_net)
    out["cancellation_rate"] = _safe_divide(
        out["cancelled_orders"], out["total_orders"]
    )
    return out.sort_values(
        ["net_revenue", "delivered_orders"], ascending=False
    ).reset_index(drop=True)


def customer_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Net revenue, orders and share by customer."""
    columns = [
        "customer_id",
        "customer_name",
        "member_Type",
        "total_orders",
        "delivered_orders",
        "net_revenue",
        "net_aov",
        "share_of_net",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    total_net = float(df[_NET].sum())
    out = df.groupby(
        ["customer_id", "customer_name", "member_Type"], as_index=False
    ).agg(
        total_orders=("order_id", "count"),
        delivered_orders=("is_delivered", "sum"),
        net_revenue=(_NET, "sum"),
    )
    out["net_aov"] = _safe_divide(out["net_revenue"], out["delivered_orders"])
    out["share_of_net"] = _safe_divide(out["net_revenue"], total_net)
    return out.sort_values("net_revenue", ascending=False).reset_index(drop=True)


def food_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Units, orders and revenue by menu item."""
    columns = [
        "Fooditem",
        "Food_Name",
        "Food_Type",
        "units",
        "total_orders",
        "net_revenue",
        "share_of_units",
        "share_of_net",
        "unit_price",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    total_units = float(df["quantity"].sum())
    total_net = float(df[_NET].sum())
    out = df.groupby(
        ["Fooditem", "Food_Name", "Food_Type"], as_index=False
    ).agg(
        units=("quantity", "sum"),
        total_orders=("order_id", "count"),
        net_revenue=(_NET, "sum"),
        unit_price=("unit_price", "first"),
    )
    out["share_of_units"] = _safe_divide(out["units"], total_units)
    out["share_of_net"] = _safe_divide(out["net_revenue"], total_net)
    return out.sort_values(["units", "net_revenue"], ascending=False).reset_index(
        drop=True
    )


def food_type_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Units and revenue by food category."""
    columns = ["Food_Type", "units", "total_orders", "net_revenue", "share_of_units"]
    if df.empty:
        return pd.DataFrame(columns=columns)

    total_units = float(df["quantity"].sum())
    out = df.groupby("Food_Type", as_index=False).agg(
        units=("quantity", "sum"),
        total_orders=("order_id", "count"),
        net_revenue=(_NET, "sum"),
    )
    out["share_of_units"] = _safe_divide(out["units"], total_units)
    return out.sort_values("units", ascending=False).reset_index(drop=True)


def _safe_divide(
    numerator: pd.Series | float, denominator: pd.Series | float
) -> pd.Series:
    """DIVIDE()-style safe division that returns 0 instead of errors/NaN."""
    num = numerator.astype(float) if isinstance(numerator, pd.Series) else float(numerator)
    den = denominator.astype(float) if isinstance(denominator, pd.Series) else float(denominator)
    result = num / den
    if isinstance(result, pd.Series):
        return result.replace([float("inf"), float("-inf")], 0).fillna(0)
    return 0.0 if result in (float("inf"), float("-inf")) or pd.isna(result) else result
