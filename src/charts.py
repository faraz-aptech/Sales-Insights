"""Plotly chart builders with a consistent, Fluent-inspired visual style."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .formatting import inr_compact

PALETTE = ["#C2410C", "#0F766E", "#D97706", "#0EA5E9", "#7C3AED", "#64748B"]
INK = "#1C1917"
MUTED = "#78716C"
GRID = "#F0EEEB"
BORDER = "#E7E5E4"
FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"
PLOTLY_CONFIG = {
    "displayModeBar": False,
    "responsive": True,
}


def _base_layout(
    fig: go.Figure,
    *,
    height: int = 320,
    showlegend: bool = False,
    margin: dict | None = None,
) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=margin or dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color="#44403C"),
        hoverlabel=dict(
            bgcolor=INK,
            bordercolor=INK,
            font=dict(family=FONT, size=12, color="#FAFAF9"),
        ),
        showlegend=showlegend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
        ),
        bargap=0.35,
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=BORDER,
        tickfont=dict(color=MUTED),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=GRID,
        zeroline=False,
        tickfont=dict(color=MUTED),
    )
    return fig


def monthly_trend(summary: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            x=summary["month_label"],
            y=summary["net_revenue"],
            mode="lines+markers",
            line=dict(color=PALETTE[0], width=3, shape="linear"),
            marker=dict(
                size=8,
                color=PALETTE[0],
                line=dict(width=2, color="#FFF7ED"),
            ),
            fill="tozeroy",
            fillcolor="rgba(194,65,12,0.07)",
            customdata=summary[["delivered_orders", "net_aov"]].to_numpy(),
            hovertemplate=(
                "<b>%{x}</b><br>Net revenue: ₹%{y:,.0f}"
                "<br>Delivered orders: %{customdata[0]:,.0f}"
                "<br>Net AOV: ₹%{customdata[1]:,.0f}<extra></extra>"
            ),
            name="Net revenue",
        )
    )
    _base_layout(fig, height=300)
    fig.update_yaxes(tickprefix="₹", tickformat=",.0f")
    return fig


def weekday_bar(summary: pd.DataFrame) -> go.Figure:
    colors = [PALETTE[1]] * len(summary)
    if not summary.empty:
        colors[int(summary["net_revenue"].idxmax())] = PALETTE[0]

    fig = go.Figure(
        go.Bar(
            x=summary["weekday"],
            y=summary["net_revenue"],
            marker_color=colors,
            marker_line_width=0,
            customdata=summary[
                ["delivered_orders", "cancellation_rate"]
            ].to_numpy(),
            hovertemplate=(
                "<b>%{x}</b><br>Net revenue: ₹%{y:,.0f}"
                "<br>Delivered orders: %{customdata[0]:,.0f}"
                "<br>Cancellation rate: %{customdata[1]:.1%}<extra></extra>"
            ),
        )
    )
    _base_layout(fig, height=300)
    fig.update_yaxes(tickprefix="₹", tickformat=",.0f")
    return fig


def payment_bar(summary: pd.DataFrame) -> go.Figure:
    colors = (PALETTE * 2)[: len(summary)]
    fig = go.Figure(
        go.Bar(
            x=summary["payment_method"],
            y=summary["net_revenue"],
            marker_color=colors,
            marker_line_width=0,
            text=[inr_compact(value) for value in summary["net_revenue"]],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=11, color=MUTED),
            customdata=summary[
                ["share_of_net", "cancellation_rate", "total_orders"]
            ].to_numpy(),
            hovertemplate=(
                "<b>%{x}</b><br>Net revenue: ₹%{y:,.0f}"
                "<br>Share of net revenue: %{customdata[0]:.1%}"
                "<br>Cancellation rate: %{customdata[1]:.1%}"
                "<br>Orders: %{customdata[2]:,.0f}<extra></extra>"
            ),
        )
    )
    _base_layout(fig, height=300, margin=dict(l=10, r=10, t=30, b=10))
    fig.update_yaxes(tickprefix="₹", tickformat=",.0f")
    return fig


def customer_bar(summary: pd.DataFrame, top_n: int = 10) -> go.Figure:
    data = summary.head(top_n).sort_values("net_revenue", ascending=True)
    colors = [PALETTE[1]] * len(data)
    for offset in range(1, min(2, len(data)) + 1):
        colors[-offset] = PALETTE[0]

    fig = go.Figure(
        go.Bar(
            x=data["net_revenue"],
            y=data["customer_name"],
            orientation="h",
            marker_color=colors,
            marker_line_width=0,
            text=[inr_compact(value) for value in data["net_revenue"]],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=11, color=MUTED),
            customdata=data[["share_of_net", "delivered_orders"]].to_numpy(),
            hovertemplate=(
                "<b>%{y}</b><br>Net revenue: ₹%{x:,.0f}"
                "<br>Share of net revenue: %{customdata[0]:.1%}"
                "<br>Delivered orders: %{customdata[1]:,.0f}<extra></extra>"
            ),
        )
    )
    _base_layout(fig, height=max(320, 24 * len(data) + 80))
    fig.update_xaxes(tickprefix="₹", tickformat=",.0f")
    fig.update_yaxes(showgrid=False)
    return fig


def restaurant_combo(summary: pd.DataFrame) -> go.Figure:
    data = summary.sort_values("delivered_orders", ascending=False)
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=data["Restaurant_Name"],
            y=data["delivered_orders"],
            name="Delivered orders",
            marker_color=PALETTE[1],
            marker_line_width=0,
            text=data["delivered_orders"],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=11, color=MUTED),
            hovertemplate=(
                "<b>%{x}</b><br>Delivered orders: %{y:,.0f}<extra></extra>"
            ),
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=data["Restaurant_Name"],
            y=data["net_aov"],
            name="Net AOV",
            mode="lines+markers",
            line=dict(color=PALETTE[0], width=3),
            marker=dict(
                size=9,
                color=PALETTE[0],
                line=dict(width=2, color="#FFF7ED"),
            ),
            hovertemplate=(
                "<b>%{x}</b><br>Net AOV: ₹%{y:,.0f}<extra></extra>"
            ),
        ),
        secondary_y=True,
    )
    _base_layout(fig, height=390, showlegend=True, margin=dict(l=10, r=10, t=34, b=46))
    fig.update_yaxes(
        title_text="Delivered orders",
        secondary_y=False,
        tickformat=",.0f",
        title_font=dict(size=11, color=MUTED),
    )
    fig.update_yaxes(
        title_text="Net AOV (₹)",
        secondary_y=True,
        showgrid=False,
        tickprefix="₹",
        tickformat=",.0f",
        title_font=dict(size=11, color=MUTED),
    )
    return fig


def cancelled_revenue_bar(summary: pd.DataFrame) -> go.Figure:
    data = summary.sort_values("cancelled_revenue", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=data["cancelled_revenue"],
            y=data["Restaurant_Name"],
            orientation="h",
            marker_color="#B91C1C",
            marker_line_width=0,
            text=[inr_compact(value) for value in data["cancelled_revenue"]],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=11, color=MUTED),
            customdata=data[
                ["cancelled_orders", "cancellation_rate"]
            ].to_numpy(),
            hovertemplate=(
                "<b>%{y}</b><br>Cancelled revenue: ₹%{x:,.0f}"
                "<br>Cancelled orders: %{customdata[0]:,.0f}"
                "<br>Cancellation rate: %{customdata[1]:.1%}<extra></extra>"
            ),
        )
    )
    _base_layout(fig, height=max(300, 38 * len(data) + 80))
    fig.update_xaxes(tickprefix="₹", tickformat=",.0f")
    fig.update_yaxes(showgrid=False)
    return fig


def food_units_bar(summary: pd.DataFrame, top_n: int = 10) -> go.Figure:
    data = summary.head(top_n).sort_values("units", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=data["units"],
            y=data["Food_Name"],
            orientation="h",
            marker_color=PALETTE[2],
            marker_line_width=0,
            text=data["units"],
            textposition="inside",
            cliponaxis=False,
            textfont=dict(size=11, color="#FFFFFF"),
            customdata=data[["net_revenue", "total_orders"]].to_numpy(),
            hovertemplate=(
                "<b>%{y}</b><br>Units sold: %{x:,.0f}"
                "<br>Net revenue: ₹%{customdata[0]:,.0f}"
                "<br>Orders: %{customdata[1]:,.0f}<extra></extra>"
            ),
        )
    )
    _base_layout(fig, height=max(320, 26 * len(data) + 80))
    fig.update_xaxes(tickformat=",.0f")
    fig.update_yaxes(showgrid=False)
    return fig


def food_type_donut(summary: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=summary["Food_Type"],
            values=summary["units"],
            hole=0.58,
            marker=dict(
                colors=(PALETTE * 2)[: len(summary)],
                line=dict(color="#FFFFFF", width=2),
            ),
            textinfo="percent",
            textfont=dict(size=11, color="#FFFFFF"),
            customdata=summary[["units", "net_revenue"]].to_numpy(),
            hovertemplate=(
                "<b>%{label}</b><br>Units: %{customdata[0]:,.0f}"
                "<br>Net revenue: ₹%{customdata[1]:,.0f}"
                "<br>Share: %{percent}<extra></extra>"
            ),
            sort=False,
        )
    )
    fig.add_annotation(
        text=(
            f"<b>{int(summary['units'].sum()):,}</b>"
            "<br><span style='font-size:11px;color:#78716C'>units</span>"
        ),
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=18, color=INK),
    )
    _base_layout(fig, height=360)
    fig.update_layout(
        showlegend=True,
        legend=dict(
            orientation="h",
            y=-0.08,
            x=0.5,
            xanchor="center",
            font=dict(size=11),
        ),
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig
