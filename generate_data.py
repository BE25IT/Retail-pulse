"""Create a deterministic retail sales dataset for the dashboard.

The data is intentionally synthetic so the project is reproducible and safe to
share.  Run `python generate_data.py` whenever you want a fresh dataset.
"""

from __future__ import annotations

from pathlib import Path
import json

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)


def build_dataset(n_orders: int = 18_000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    state_map = {
        "North": ["Delhi", "Punjab", "Haryana", "Uttar Pradesh"],
        "South": ["Karnataka", "Tamil Nadu", "Telangana", "Kerala"],
        "East": ["West Bengal", "Bihar", "Odisha", "Jharkhand"],
        "West": ["Maharashtra", "Gujarat", "Rajasthan", "Goa"],
    }
    product_catalog = [
        ("Technology", "Laptops", "Apex Pro 14 Laptop", 72000, 0.27),
        ("Technology", "Mobiles", "Nova X Smartphone", 28000, 0.21),
        ("Technology", "Accessories", "Pulse Wireless Headphones", 4200, 0.35),
        ("Technology", "Accessories", "Orbit Mechanical Keyboard", 3600, 0.32),
        ("Technology", "Cameras", "Vista Mirrorless Camera", 54000, 0.24),
        ("Furniture", "Chairs", "Ergo Mesh Chair", 9800, 0.18),
        ("Furniture", "Tables", "Craft Oak Study Table", 14500, 0.16),
        ("Furniture", "Storage", "Stack Modular Cabinet", 7600, 0.20),
        ("Furniture", "Decor", "Luma Desk Lamp", 1800, 0.31),
        ("Office Supplies", "Paper", "Everyday Copy Paper", 540, 0.34),
        ("Office Supplies", "Binders", "Flexi File Binder", 320, 0.38),
        ("Office Supplies", "Art", "ColorPro Marker Set", 680, 0.36),
        ("Office Supplies", "Labels", "QuickPrint Label Pack", 450, 0.33),
        ("Office Supplies", "Stationery", "Focus Notebook", 260, 0.40),
    ]

    products = np.array(product_catalog, dtype=object)
    product_weights = np.array([
        0.075, 0.10, 0.11, 0.08, 0.055, 0.08, 0.055, 0.07, 0.09,
        0.09, 0.07, 0.06, 0.055, 0.07,
    ])
    product_idx = rng.choice(len(products), n_orders, p=product_weights / product_weights.sum())
    dates = pd.to_datetime(rng.integers(
        pd.Timestamp("2024-01-01").value // 10**9,
        (pd.Timestamp("2025-12-31").value // 10**9) + 1,
        n_orders,
    ), unit="s").normalize()

    regions = rng.choice(["North", "South", "East", "West"], n_orders, p=[0.27, 0.23, 0.22, 0.28])
    categories = products[product_idx, 0]
    sub_categories = products[product_idx, 1]
    product_names = products[product_idx, 2]
    base_prices = products[product_idx, 3].astype(float)
    margin_rates = products[product_idx, 4].astype(float)
    segments = rng.choice(["Consumer", "Corporate", "Home Office"], n_orders, p=[0.54, 0.28, 0.18])
    ship_modes = rng.choice(["Standard", "Second Class", "First Class", "Same Day"], n_orders, p=[0.56, 0.20, 0.18, 0.06])
    quantities = rng.integers(1, 7, n_orders)

    month = dates.month.to_numpy()
    seasonal = 1 + 0.13 * np.sin((month - 2) / 12 * 2 * np.pi) + np.where(np.isin(month, [10, 11, 12]), 0.12, 0)
    category_discount = np.select(
        [categories == "Furniture", categories == "Technology"],
        [0.12, 0.08], default=0.06,
    )
    segment_discount = np.select([segments == "Corporate", segments == "Home Office"], [0.045, 0.018], default=0)
    discount = np.clip(category_discount + segment_discount + rng.normal(0, 0.025, n_orders), 0, 0.35)
    sales = base_prices * quantities * seasonal * (1 - discount) * rng.normal(1, 0.045, n_orders)
    variable_cost = base_prices * quantities * (1 - margin_rates)
    freight = np.where(ship_modes == "Same Day", 1.8, np.where(ship_modes == "First Class", 1.25, 0.8)) * (80 + base_prices * 0.003)
    profit = sales - variable_cost - freight
    # High discounts are a deliberate source of loss-making orders.
    profit -= np.maximum(discount - 0.20, 0) * sales * 0.75

    state_choices = [rng.choice(state_map[r]) for r in regions]
    customers = rng.choice([
        "Aarav Mehta", "Diya Shah", "Kabir Rao", "Anaya Iyer", "Vivaan Kapoor",
        "Sara Khan", "Arjun Nair", "Myra Singh", "Advik Joshi", "Ishita Das",
    ], n_orders)

    df = pd.DataFrame({
        "Order ID": [f"ORD-{i:05d}" for i in range(1, n_orders + 1)],
        "Order Date": dates,
        "Year": dates.year,
        "Month": dates.month,
        "Month Name": dates.strftime("%b"),
        "Region": regions,
        "State": state_choices,
        "Segment": segments,
        "Category": categories,
        "Sub-Category": sub_categories,
        "Product": product_names,
        "Customer Name": customers,
        "Ship Mode": ship_modes,
        "Quantity": quantities,
        "Discount": np.round(discount, 3),
        "Sales": np.round(sales, 2),
        "Profit": np.round(profit, 2),
    })
    return df.sort_values("Order Date").reset_index(drop=True)


def main() -> None:
    df = build_dataset()
    csv_path = DATA_DIR / "retail_sales.csv"
    df.to_csv(csv_path, index=False, date_format="%Y-%m-%d")
    stats = {
        "rows": int(len(df)),
        "date_min": df["Order Date"].min().strftime("%Y-%m-%d"),
        "date_max": df["Order Date"].max().strftime("%Y-%m-%d"),
        "sales": round(float(df["Sales"].sum()), 2),
        "profit": round(float(df["Profit"].sum()), 2),
        "orders": int(df["Order ID"].nunique()),
        "customers": int(df["Customer Name"].nunique()),
    }
    (DATA_DIR / "data_dictionary.json").write_text(json.dumps({
        "Order ID": "Unique order identifier",
        "Order Date": "Date the order was placed",
        "Year": "Calendar year derived from Order Date",
        "Region": "Sales region",
        "State": "Customer state",
        "Segment": "Customer segment",
        "Category": "Product category",
        "Sub-Category": "Product sub-category",
        "Product": "Product name",
        "Ship Mode": "Delivery speed selected by customer",
        "Quantity": "Units in the order",
        "Discount": "Discount rate applied to the order",
        "Sales": "Net order value after discount (INR)",
        "Profit": "Estimated order profit after product cost and freight (INR)",
    }, indent=2), encoding="utf-8")
    print(f"Wrote {len(df):,} orders to {csv_path}")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
