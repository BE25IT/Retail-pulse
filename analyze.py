"""Prepare compact dashboard data and a presentation-ready insight report."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"


def money(value: float) -> str:
    value = float(value)
    if abs(value) >= 1e7:
        return f"₹{value / 1e7:.2f} Cr"
    if abs(value) >= 1e5:
        return f"₹{value / 1e5:.2f} L"
    return f"₹{value:,.0f}"


def main() -> None:
    csv_path = DATA_DIR / "retail_sales.csv"
    df = pd.read_csv(csv_path, parse_dates=["Order Date"])
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month

    group_cols = ["Year", "Month", "Region", "Category", "Segment", "Product"]
    grouped = (
        df.groupby(group_cols, as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"), Quantity=("Quantity", "sum"))
    )
    grouped[["Sales", "Profit"]] = grouped[["Sales", "Profit"]].round(2)
    payload = {
        "groups": grouped.to_dict(orient="records"),
        "meta": {
            "dateMin": df["Order Date"].min().strftime("%Y-%m-%d"),
            "dateMax": df["Order Date"].max().strftime("%Y-%m-%d"),
            "source": "Synthetic retail orders generated with generate_data.py",
        },
    }
    js_path = DATA_DIR / "dashboard_data.js"
    js_path.write_text("window.RETAIL_DATA = " + json.dumps(payload, separators=(",", ":"), ensure_ascii=True) + ";", encoding="utf-8")

    by_category = df.groupby("Category", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
    by_region = df.groupby("Region", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
    by_product = df.groupby(["Product", "Category"], as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique")).sort_values("Sales", ascending=False)
    by_year = df.groupby("Year", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
    monthly = df.groupby(["Year", "Month"], as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    peak = monthly.loc[monthly["Sales"].idxmax()]
    growth = ((by_year.loc[by_year["Year"].idxmax(), "Sales"] / by_year.loc[by_year["Year"].idxmin(), "Sales"]) - 1) * 100
    top_category = by_category.sort_values("Sales", ascending=False).iloc[0]
    top_region = by_region.sort_values("Sales", ascending=False).iloc[0]
    top_product = by_product.iloc[0]
    loss_products = by_product.sort_values("Profit").head(3)

    report = f"""# Retail Sales Analytics Dashboard

## Executive summary

This project analyzes **{len(df):,} synthetic retail orders** from {df['Order Date'].min():%d %b %Y} to {df['Order Date'].max():%d %b %Y}. Total sales were **{money(df['Sales'].sum())}**, with **{money(df['Profit'].sum())}** estimated profit and an overall margin of **{df['Profit'].sum() / df['Sales'].sum() * 100:.1f}%**.

## Key findings

1. **{top_category['Category']}** is the leading category, contributing {money(top_category['Sales'])} in sales and {money(top_category['Profit'])} in profit.
2. **{top_region['Region']}** is the strongest region with {money(top_region['Sales'])} in sales across {int(top_region['Orders']):,} orders.
3. **{top_product['Product']}** is the top product by sales ({money(top_product['Sales'])}).
4. Sales changed **{growth:+.1f}%** from {int(by_year['Year'].min())} to {int(by_year['Year'].max())}.
5. The highest-sales period was **{int(peak['Month']):02d}/{int(peak['Year'])}**, generating {money(peak['Sales'])}.

## Recommended actions

- Protect availability and marketing investment for the leading category and region.
- Review discounting and freight costs on low-margin products before expanding promotions.
- Use the dashboard filters to compare Consumer, Corporate, and Home Office behavior before setting segment-specific targets.

## Low-profit products to review

""" + "\n".join(f"- {row['Product']}: {money(row['Profit'])} profit on {money(row['Sales'])} sales" for _, row in loss_products.iterrows()) + f"""

## Data and method

The dataset is synthetic and reproducible. Run `python generate_data.py` to regenerate the orders, then `python analyze.py` to refresh the compact browser payload and this report. Profit is an estimate derived from product margin, discount, and freight assumptions; it is intended for learning and dashboard demonstration rather than financial reporting.
"""
    (ROOT / "report.md").write_text(report, encoding="utf-8")
    print(f"Wrote {len(grouped):,} aggregate rows to {js_path}")
    print(f"Wrote report to {ROOT / 'report.md'}")


if __name__ == "__main__":
    main()
