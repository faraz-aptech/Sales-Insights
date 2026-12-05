"""Rebuild the app's CSV data from the bundled Excel sources.

The Power BI model reads four monthly order workbooks plus ``Other Data.xlsx``.
Unit prices are not present in the Excel file; they are defined in the Power
Query step of ``Food_Details`` in the semantic model and are reproduced here
verbatim.

Usage:
    uv run python scripts/prepare_data.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data"

# ItemCode -> (unit price in INR, price source). Mirrors Food_Details in the
# Power BI semantic model (Web = based on online listings, Est = estimated).
PRICES: dict[int, tuple[int, str]] = {
    2141: (220, "Web"),
    2142: (380, "Est"),
    2143: (60, "Web"),
    2144: (120, "Est"),
    2145: (180, "Est"),
    2146: (80, "Est"),
    2147: (40, "Web"),
    2148: (220, "Est"),
    2149: (300, "Web"),
    2150: (140, "Web"),
    2151: (280, "Est"),
    2152: (280, "Web"),
    2153: (100, "Est"),
    2154: (120, "Est"),
    2155: (80, "Est"),
    2160: (90, "Est"),
    2161: (420, "Est"),
    2162: (200, "Est"),
    2163: (200, "Est"),
    2164: (30, "Web"),
    2165: (450, "Est"),
    2166: (300, "Est"),
    2167: (260, "Est"),
}


def load_orders() -> pd.DataFrame:
    """Load and concatenate the four monthly order workbooks."""
    files = sorted(
        p for p in RAW_DIR.glob("*.xlsx") if not p.name.startswith("~$")
    )
    order_files = [p for p in files if p.name != "Other Data.xlsx"]
    if not order_files:
        raise FileNotFoundError(f"No monthly order workbooks found in {RAW_DIR}")

    frames = [pd.read_excel(path) for path in order_files]
    orders = pd.concat(frames, ignore_index=True)

    # Power Query fixes the source spellings before loading the model.
    orders = orders.rename(
        columns={
            "Resturant_ID": "Restaurant_ID",
            "deliver_status": "delivery_status",
        }
    )
    orders["orderDate"] = pd.to_datetime(orders["orderDate"]).dt.date
    orders = orders.sort_values(["orderDate", "order_id"]).reset_index(drop=True)
    orders.insert(0, "serial_no", range(1, len(orders) + 1))
    return orders


def load_dimensions() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load and clean the three dimension sheets."""
    path = RAW_DIR / "Other Data.xlsx"

    customers = pd.read_excel(path, sheet_name="Customer Details")
    customers = customers.rename(
        columns={
            "customer_id": "customer_id",
            "customer_name": "customer_name",
            "member_Type": "member_Type",
        }
    )
    # Same substitutions as the Power BI query: G -> Gold, R -> Regular.
    customers["member_Type"] = (
        customers["member_Type"].replace({"G": "Gold", "R": "Regular"})
    )

    restaurants = pd.read_excel(path, sheet_name="Resturant_Details").rename(
        columns={
            "Resturant_Code": "Restaurant_Code",
            "Resturant_Name": "Restaurant_Name",
            "Resturant_type": "Restaurant_Type",
        }
    )

    food = pd.read_excel(path, sheet_name="Food_Details").rename(
        columns={
            "Item Code": "ItemCode",
            "Food Name": "Food_Name",
            "Food Type": "Food_Type",
        }
    )
    food["Price"] = food["ItemCode"].map(lambda code: PRICES.get(code, (None, None))[0])
    food["Price_Source"] = food["ItemCode"].map(
        lambda code: PRICES.get(code, (None, None))[1]
    )
    food = food[["ItemCode", "Food_Name", "Food_Type", "Price", "Price_Source"]]

    missing = food["Price"].isna()
    if missing.any():
        missing_codes = food.loc[missing, "ItemCode"].tolist()
        raise ValueError(f"Missing prices for item codes: {missing_codes}")

    return customers, restaurants, food


def build_fact(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    restaurants: pd.DataFrame,
    food: pd.DataFrame,
) -> pd.DataFrame:
    """Join dimensions and derive the row-level revenue used by the measures."""
    fact = (
        orders.merge(customers, on="customer_id", how="left", validate="many_to_one")
        .merge(
            restaurants,
            left_on="Restaurant_ID",
            right_on="Restaurant_Code",
            how="left",
            validate="many_to_one",
        )
        .merge(
            food,
            left_on="Fooditem",
            right_on="ItemCode",
            how="left",
            validate="many_to_one",
        )
    )
    fact["revenue"] = fact["quantity"] * fact["Price"]
    fact = fact.rename(columns={"Price": "unit_price"})

    columns = [
        "serial_no",
        "order_id",
        "orderDate",
        "customer_id",
        "customer_name",
        "member_Type",
        "Restaurant_ID",
        "Restaurant_Name",
        "Restaurant_Type",
        "Fooditem",
        "Food_Name",
        "Food_Type",
        "quantity",
        "delivery_status",
        "payment_method",
        "unit_price",
        "Price_Source",
        "revenue",
    ]
    return fact[columns]


def main() -> None:
    customers, restaurants, food = load_dimensions()
    orders = load_orders()
    fact = build_fact(orders, customers, restaurants, food)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fact.to_csv(OUT_DIR / "orders.csv", index=False, date_format="%Y-%m-%d")
    customers.to_csv(OUT_DIR / "customers.csv", index=False)
    restaurants.to_csv(OUT_DIR / "restaurants.csv", index=False)
    food.to_csv(OUT_DIR / "food_details.csv", index=False)

    print(f"Wrote {len(fact):,} orders to {OUT_DIR / 'orders.csv'}")
    print(f"Total revenue: INR {fact['revenue'].sum():,.0f}")
    print(
        "Net revenue:   INR "
        f"{fact.loc[fact['delivery_status'] == 'Delivered', 'revenue'].sum():,.0f}"
    )


if __name__ == "__main__":
    main()
