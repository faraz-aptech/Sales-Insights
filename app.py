"""Sales Insights — an interactive Streamlit recreation of the Power BI report."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.charts import (
    PLOTLY_CONFIG,
    cancelled_revenue_bar,
    customer_bar,
    food_type_donut,
    food_units_bar,
    monthly_trend,
    payment_bar,
    restaurant_combo,
    weekday_bar,
)
from src.data import (
    STATUSES,
    filter_orders,
    load_orders,
)
from src.formatting import inr, number, pct
from src.insights import (
    cancelled_insight,
    customer_insight,
    food_insight,
    food_type_insight,
    monthly_insight,
    payment_insight,
    restaurant_insight,
    weekday_insight,
)
from src.metrics import (
    compute_kpis,
    customer_summary,
    food_summary,
    food_type_summary,
    monthly_summary,
    payment_summary,
    restaurant_summary,
    weekday_summary,
)
from src.theme import (
    footer,
    hero,
    inject_css,
    kpi_card,
    section_header,
)

st.set_page_config(
    page_title="Sales Insights | Restaurant Orders",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="auto",
)
inject_css()


@st.cache_data(show_spinner=False)
def get_orders() -> pd.DataFrame:
    return load_orders()


df = get_orders()
min_date = df["orderDate"].min().date()
max_date = df["orderDate"].max().date()

restaurant_options = sorted(df["Restaurant_Name"].unique())
cuisine_options = sorted(df["Restaurant_Type"].unique())
payment_options = sorted(df["payment_method"].unique())
member_options = sorted(df["member_Type"].unique())
food_type_options = sorted(df["Food_Type"].unique())

DEFAULTS: dict[str, object] = {
    "date_range": (min_date, max_date),
    "f_restaurants": restaurant_options,
    "f_cuisines": cuisine_options,
    "f_payments": payment_options,
    "f_statuses": STATUSES,
    "f_members": member_options,
    "f_food_types": food_type_options,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Sidebar -------------------------------------------------------------------
st.sidebar.markdown(
    '<div class="hero-eyebrow">Filters</div>', unsafe_allow_html=True
)
st.sidebar.markdown(
    '<div class="section-title" style="font-size:1.35rem;margin-bottom:2px;">'
    "Slice the dashboard</div>",
    unsafe_allow_html=True,
)
st.sidebar.caption("Every KPI, chart and table updates with these selections.")

if st.sidebar.button("Reset filters", width="stretch"):
    for key, value in DEFAULTS.items():
        st.session_state[key] = value
    st.rerun()

date_range = st.sidebar.date_input(
    "Order date",
    min_value=min_date,
    max_value=max_date,
    key="date_range",
)
restaurants = st.sidebar.multiselect(
    "Restaurant", restaurant_options, key="f_restaurants"
)
cuisines = st.sidebar.multiselect(
    "Cuisine", cuisine_options, key="f_cuisines"
)
payments = st.sidebar.multiselect(
    "Payment method", payment_options, key="f_payments"
)
statuses = st.sidebar.multiselect(
    "Order status", STATUSES, key="f_statuses"
)
members = st.sidebar.multiselect(
    "Membership", member_options, key="f_members"
)
food_types = st.sidebar.multiselect(
    "Food category", food_type_options, key="f_food_types"
)

st.sidebar.markdown("---")
with st.sidebar.expander("Measure definitions"):
    st.markdown(
        """
- **Net Revenue** — revenue from delivered orders only.
- **Total Revenue** — all orders, including cancelled.
- **Net AOV** — net revenue ÷ delivered orders.
- **Cancellation Rate** — cancelled orders ÷ all orders.
- **Share of Net Revenue** — share within the current filters.
"""
    )
st.sidebar.caption(
    "Revenue = quantity × unit price from the Power BI model. "
    "7 of 23 menu prices come from online listings; 16 are estimates."
)

# Filtering -----------------------------------------------------------------
if isinstance(date_range, (tuple, list)):
    start_date, end_date = date_range[0], date_range[-1]
else:
    start_date = end_date = date_range
if start_date > end_date:
    start_date, end_date = end_date, start_date

filtered = filter_orders(
    df,
    start_date=start_date,
    end_date=end_date,
    restaurants=restaurants,
    restaurant_types=cuisines,
    payment_methods=payments,
    statuses=statuses,
    member_types=members,
    food_types=food_types,
)


def render_header(frame: pd.DataFrame) -> None:
    if frame.empty:
        span = "No matching orders"
        restaurants_count = 0
        customers_count = 0
    else:
        span = (
            f"{frame['orderDate'].min():%b %d, %Y} – "
            f"{frame['orderDate'].max():%b %d, %Y}"
        )
        restaurants_count = frame["Restaurant_Name"].nunique()
        customers_count = frame["customer_name"].nunique()

    chips = [
        (span, ""),
        (f"{len(frame):,} orders", "teal"),
        (f"{restaurants_count} restaurants", "teal"),
        (f"{customers_count} customers", "teal"),
    ]
    st.markdown(
        hero(
            "Sales Insights",
            "A live view of restaurant demand, revenue quality and cancellation "
            "risk — rebuilt from the Power BI Sales Insights report.",
            chips,
        ),
        unsafe_allow_html=True,
    )


render_header(filtered)

if filtered.empty:
    st.warning(
        "No orders match the current filters. Adjust the sidebar selections "
        "or reset the filters."
    )
    st.stop()

kpis = compute_kpis(filtered)

# KPI cards -----------------------------------------------------------------
kpi_cards = [
    (
        "Net Revenue",
        inr(kpis["net_revenue"]),
        f"{pct(kpis['net_share_of_total'])} of {inr(kpis['total_revenue'])} total revenue",
        "#C2410C",
    ),
    (
        "Delivered Orders",
        number(kpis["delivered_orders"]),
        f"{pct(kpis['delivered_share'])} of {number(kpis['total_orders'])} orders",
        "#0F766E",
    ),
    (
        "Net Avg Order Value",
        inr(kpis["net_aov"]),
        "Net revenue ÷ delivered orders",
        "#D97706",
    ),
    (
        "Cancellation Rate",
        pct(kpis["cancellation_rate"]),
        f"{number(kpis['cancelled_orders'])} orders · {inr(kpis['cancelled_revenue'])} lost",
        "#B91C1C",
    ),
]
st.markdown(
    '<div class="kpi-grid">'
    + "".join(kpi_card(*card) for card in kpi_cards)
    + "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="section-sub" style="margin:10px 0 16px;">'
    f"Total orders <b>{number(kpis['total_orders'])}</b> · "
    f"Units sold <b>{number(kpis['total_units'])}</b> · "
    f"Units per order <b>{kpis['units_per_order']:.2f}</b> · "
    f"Avg order value <b>{inr(kpis['avg_order_value'])}</b>"
    "</div>",
    unsafe_allow_html=True,
)

# Tabs ----------------------------------------------------------------------
tab_sales, tab_restaurants, tab_menu, tab_data = st.tabs(
    ["Sales Insights", "Restaurants", "Menu & Customers", "Order Data"]
)

# Sales Insights ------------------------------------------------------------
with tab_sales:
    monthly = monthly_summary(filtered)
    with st.container(border=True):
        st.markdown(
            section_header("Net revenue by month", monthly_insight(monthly)),
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            monthly_trend(monthly),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

    weekday_col, payment_col = st.columns(2, gap="medium")
    weekday = weekday_summary(filtered)
    with weekday_col:
        with st.container(border=True):
            st.markdown(
                section_header("Revenue by weekday", weekday_insight(weekday)),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                weekday_bar(weekday),
                width="stretch",
                config=PLOTLY_CONFIG,
            )

    payment = payment_summary(filtered)
    with payment_col:
        with st.container(border=True):
            st.markdown(
                section_header(
                    "Revenue by payment method", payment_insight(payment)
                ),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                payment_bar(payment),
                width="stretch",
                config=PLOTLY_CONFIG,
            )

    customers = customer_summary(filtered)
    with st.container(border=True):
        st.markdown(
            section_header(
                "Top customers by net revenue", customer_insight(customers)
            ),
            unsafe_allow_html=True,
        )
        max_customers = len(customers)
        if max_customers > 5:
            top_n = st.slider(
                "Customers shown",
                min_value=5,
                max_value=max_customers,
                value=min(10, max_customers),
                key="customer_top_n",
            )
        else:
            top_n = max_customers
        st.plotly_chart(
            customer_bar(customers, top_n),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

# Restaurants ---------------------------------------------------------------
with tab_restaurants:
    restaurants_df = restaurant_summary(filtered)
    with st.container(border=True):
        st.markdown(
            section_header(
                "Delivered orders vs net AOV",
                restaurant_insight(restaurants_df),
            ),
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            restaurant_combo(restaurants_df),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

    with st.container(border=True):
        st.markdown(
            section_header(
                "Cancelled revenue by restaurant",
                cancelled_insight(restaurants_df),
            ),
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            cancelled_revenue_bar(restaurants_df),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

    st.markdown("#### Restaurant scorecard")
    scorecard = restaurants_df.copy()
    scorecard["share_of_net_pct"] = scorecard["share_of_net"] * 100
    scorecard["cancellation_rate_pct"] = scorecard["cancellation_rate"] * 100
    st.dataframe(
        scorecard[
            [
                "Restaurant_Name",
                "Restaurant_Type",
                "total_orders",
                "delivered_orders",
                "cancelled_orders",
                "net_revenue",
                "cancelled_revenue",
                "net_aov",
                "share_of_net_pct",
                "cancellation_rate_pct",
            ]
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "Restaurant_Name": st.column_config.TextColumn("Restaurant"),
            "Restaurant_Type": st.column_config.TextColumn("Cuisine"),
            "total_orders": st.column_config.NumberColumn("Orders", format="%.0f"),
            "delivered_orders": st.column_config.NumberColumn(
                "Delivered", format="%.0f"
            ),
            "cancelled_orders": st.column_config.NumberColumn(
                "Cancelled", format="%.0f"
            ),
            "net_revenue": st.column_config.NumberColumn(
                "Net revenue (₹)", format="%.0f"
            ),
            "cancelled_revenue": st.column_config.NumberColumn(
                "Cancelled revenue (₹)", format="%.0f"
            ),
            "net_aov": st.column_config.NumberColumn(
                "Net AOV (₹)", format="%.0f"
            ),
            "share_of_net_pct": st.column_config.NumberColumn(
                "Share of net", format="%.1f%%"
            ),
            "cancellation_rate_pct": st.column_config.NumberColumn(
                "Cancellation rate", format="%.1f%%"
            ),
        },
    )

# Menu & Customers ----------------------------------------------------------
with tab_menu:
    food = food_summary(filtered)
    food_types_df = food_type_summary(filtered)

    food_col, type_col = st.columns([1.55, 1], gap="medium")
    with food_col:
        with st.container(border=True):
            st.markdown(
                section_header("Most ordered menu items", food_insight(food)),
                unsafe_allow_html=True,
            )
            max_food = len(food)
            if max_food > 5:
                top_food = st.slider(
                    "Items shown",
                    min_value=5,
                    max_value=max_food,
                    value=min(10, max_food),
                    key="food_top_n",
                )
            else:
                top_food = max_food
            st.plotly_chart(
                food_units_bar(food, top_food),
                width="stretch",
                config=PLOTLY_CONFIG,
            )

    with type_col:
        with st.container(border=True):
            st.markdown(
                section_header(
                    "Units by food category",
                    food_type_insight(food_types_df),
                ),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                food_type_donut(food_types_df),
                width="stretch",
                config=PLOTLY_CONFIG,
            )

    st.markdown("#### Customer leaderboard")
    customer_table = customer_summary(filtered).copy()
    customer_table["share_of_net_pct"] = customer_table["share_of_net"] * 100
    st.dataframe(
        customer_table[
            [
                "customer_name",
                "member_Type",
                "total_orders",
                "delivered_orders",
                "net_revenue",
                "net_aov",
                "share_of_net_pct",
            ]
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "customer_name": st.column_config.TextColumn("Customer"),
            "member_Type": st.column_config.TextColumn("Membership"),
            "total_orders": st.column_config.NumberColumn("Orders", format="%.0f"),
            "delivered_orders": st.column_config.NumberColumn(
                "Delivered", format="%.0f"
            ),
            "net_revenue": st.column_config.NumberColumn(
                "Net revenue (₹)", format="%.0f"
            ),
            "net_aov": st.column_config.NumberColumn(
                "Net AOV (₹)", format="%.0f"
            ),
            "share_of_net_pct": st.column_config.NumberColumn(
                "Share of net", format="%.1f%%"
            ),
        },
    )

# Order Data ----------------------------------------------------------------
with tab_data:
    st.markdown(
        section_header(
            "Order-level data",
            "Every row after the sidebar filters. Download the selection for "
            "offline analysis.",
        ),
        unsafe_allow_html=True,
    )
    table = filtered[
        [
            "serial_no",
            "order_id",
            "orderDate",
            "customer_name",
            "member_Type",
            "Restaurant_Name",
            "Restaurant_Type",
            "Food_Name",
            "Food_Type",
            "quantity",
            "delivery_status",
            "payment_method",
            "unit_price",
            "revenue",
        ]
    ].copy()
    table["orderDate"] = table["orderDate"].dt.date
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        height=520,
        column_config={
            "serial_no": st.column_config.NumberColumn("Serial", format="%.0f"),
            "order_id": st.column_config.NumberColumn("Order ID", format="%.0f"),
            "orderDate": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
            "customer_name": st.column_config.TextColumn("Customer"),
            "member_Type": st.column_config.TextColumn("Membership"),
            "Restaurant_Name": st.column_config.TextColumn("Restaurant"),
            "Restaurant_Type": st.column_config.TextColumn("Cuisine"),
            "Food_Name": st.column_config.TextColumn("Food item"),
            "Food_Type": st.column_config.TextColumn("Category"),
            "quantity": st.column_config.NumberColumn("Qty", format="%.0f"),
            "delivery_status": st.column_config.TextColumn("Status"),
            "payment_method": st.column_config.TextColumn("Payment"),
            "unit_price": st.column_config.NumberColumn(
                "Unit price (₹)", format="%.0f"
            ),
            "revenue": st.column_config.NumberColumn(
                "Revenue (₹)", format="%.0f"
            ),
        },
    )
    st.download_button(
        "Download filtered orders (CSV)",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="restaurant_orders_filtered.csv",
        mime="text/csv",
    )

st.markdown(
    footer(
        "Recreated from the Power BI “Sales Insights” report · Built with "
        "Streamlit · Net revenue includes delivered orders only · "
        "Cancellation rate uses all orders as the denominator."
    ),
    unsafe_allow_html=True,
)
