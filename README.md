# Sales Insights — Restaurant Orders

An interactive Streamlit recreation of the **Power BI “Sales Insights”** restaurant dashboard. The app keeps the original model's business logic while adding a responsive layout, cross-filtering sidebar, drill-down tables and CSV export.

The original Power BI project is untouched. Everything lives in this folder.

## What's inside

| Tab | Contents |
| --- | --- |
| **Sales Insights** | Four KPI cards, monthly net-revenue trend, weekday revenue, payment-method mix and top customers. |
| **Restaurants** | Delivered orders vs. net AOV combo chart, cancelled revenue by restaurant and a full scorecard. |
| **Menu & Customers** | Most ordered menu items, units by food category and a customer leaderboard. |
| **Order Data** | Every filtered order row with formatted columns and a CSV download. |

All charts, KPIs and tables respond to the sidebar filters:

- order date range
- restaurant
- cuisine
- payment method
- order status
- membership tier
- food category

## Verified parity with Power BI

The full dataset (2,746 orders, Jan 1 – Apr 30 2024) reproduces the original report's insights:

| Insight | Value |
| --- | --- |
| Net revenue | ₹26,97,030 |
| Delivered orders | 2,588 of 2,746 |
| Net average order value | ₹1,042 |
| Cancellation rate | 5.75% |
| Peak month | March 2024 — ₹8,07,570 |
| April change vs. March | −35.2% |
| Monday vs. Wednesday revenue | 1.93× |
| UPI share of net revenue | 62.5% |
| Card cancellation rate | 7.6% |
| Saravana Bhavan share of cancelled revenue | 49.2% |
| Bukhara | 749 orders (711 delivered), lowest net AOV (₹497) |
| Top two customers' share of net revenue | 31.7% |

The DAX definitions are mirrored one-for-one:

| Measure | DAX | Streamlit implementation |
| --- | --- | --- |
| Total Units | `SUM(quantity)` | `quantity.sum()` |
| Total Orders | `COUNTROWS('Order Data')` | `len(df)` |
| Total Revenue | `SUMX(quantity × RELATED(Price))` | `(quantity × unit_price).sum()` |
| Net Revenue | `CALCULATE(Total Revenue, status = "Delivered")` | revenue where delivered |
| Cancelled Revenue | `CALCULATE(Total Revenue, status = "Cancelled")` | revenue where cancelled |
| Net Avg Order Value | `DIVIDE(Net Revenue, Delivered Orders)` | net revenue ÷ delivered orders |
| Cancellation Rate | `DIVIDE(Cancelled Orders, Total Orders)` | cancelled ÷ **all** orders |
| Share of Net Revenue | `DIVIDE(Net Revenue, CALCULATE(Net Revenue, ALLSELECTED()))` | group net ÷ filtered net |

## Project structure

```text
restaurant-sales-insights/
├── app.py                     # Streamlit entry point
├── src/
│   ├── charts.py              # Plotly chart builders
│   ├── data.py                # loading, derived fields, filters
│   ├── formatting.py          # INR / percentage formatting
│   ├── insights.py            # dynamic insight sentences
│   ├── metrics.py             # DAX-equivalent measures
│   └── theme.py               # CSS and HTML components
├── scripts/
│   └── prepare_data.py        # rebuilds CSVs from the raw Excel files
├── data/
│   ├── raw/                   # original Excel workbooks (bundled)
│   ├── orders.csv             # prepared fact table
│   ├── customers.csv
│   ├── restaurants.csv
│   └── food_details.csv
├── tests/
│   ├── test_metrics.py        # parity tests against Power BI totals
│   └── test_app.py            # Streamlit smoke test
├── .streamlit/config.toml     # theme + server config
├── pyproject.toml             # uv project + dependencies
├── requirements.txt           # Streamlit Community Cloud dependencies
└── README.md
```

## Run locally with uv

```bash
cd restaurant-sales-insights
uv sync
uv run streamlit run app.py
```

Open <http://localhost:8501>.

Run the tests:

```bash
uv run pytest
```

Rebuild the CSV data from the bundled Excel workbooks:

```bash
uv run python scripts/prepare_data.py
```

## Deploy to Streamlit Community Cloud (free)

The project is already published at <https://github.com/faraz-aptech/Sales-Insights>.

1. Go to <https://share.streamlit.io> → **New app**.
2. Choose **GitHub** and select `faraz-aptech/Sales-Insights`, branch `main`.
3. Set the main file path to `app.py`.
4. Deploy. No secrets, database or paid service is required.

`requirements.txt` pins the three runtime dependencies, so the free tier is enough.

## Data provenance and notes

- Source: four monthly workbooks (`January_24.xlsx` … `April_24.xlsx`) and `Other Data.xlsx` from the Power BI practice dataset, bundled under `data/raw/`.
- Unit prices are not stored in the Excel file. They are defined in the `Food_Details` Power Query step of the semantic model and reproduced exactly in `scripts/prepare_data.py`.
- 7 of 23 prices are based on online listings (`Web`); 16 are estimates (`Est`). This matches `Food_Details[Price_Source]`.
- Revenue is in Indian rupees (INR).
- **Net revenue** includes delivered orders only. **Total revenue** includes cancelled orders.
- **Cancellation rate** always uses all orders as the denominator, exactly like the DAX measure.
- During the build, the **Power BI Authoring MCP server** (local, read-only) was connected to `orders.SemanticModel/definition`. It loaded 5 tables, 28 columns, 12 measures and 4 relationships, and confirmed every DAX expression. Offline PBIP connections cannot execute DAX row queries (that requires a live Power BI Desktop or Fabric model), so data totals were validated against the bundled workbooks instead.
