# Retail Pulse — Retail Sales Analytics Dashboard

Retail Pulse is a presentation-ready major data analytics project based on the first option in the supplied project list: **Retail Sales Analytics Dashboard**. It turns order-level data into an interactive view of sales, estimated profit, margin, product performance, and regional scorecards.

## Open the finished dashboard

Double-click **`index.html`**. It is a standalone browser dashboard and does not require a server, database, Power BI, or a JavaScript build step.

## Reproduce the analysis

```powershell
python -m pip install -r requirements.txt
python generate_data.py
python analyze.py
```

The first command creates `data/retail_sales.csv`. The second creates the compact `data/dashboard_data.js` payload used by the browser and refreshes `report.md`.

## Project contents

- `index.html` — responsive interactive dashboard with filters, KPI cards, SVG charts, scorecards, insights, and filtered CSV download.
- `generate_data.py` — deterministic synthetic data generator (18,000 orders; 2024–2025).
- `analyze.py` — aggregation pipeline and automated executive report writer.
- `data/retail_sales.csv` — order-level dataset used by the project.
- `data/dashboard_data.js` — browser-ready aggregate payload.
- `data/data_dictionary.json` — field definitions and business meaning.
- `report.md` — executive summary, key findings, recommendations, and methodology.

## Suggested presentation story

1. **Business question:** Which products, categories, and regions drive profitable growth?
2. **Data preparation:** Generate/validate orders, derive year/month fields, and aggregate sales, profit, orders, and quantity.
3. **Dashboard walkthrough:** Start with portfolio KPIs, then filter by year, region, category, and segment.
4. **Insights:** Explain the leading category/region, peak season, top product, and low-profit products.
5. **Recommendation:** Protect high-performing areas while reviewing heavy discounts and freight costs on low-margin products.

## Important data note

The dataset is synthetic and reproducible, created for an academic demonstration. Profit is an estimate based on product margin, discount, and freight assumptions; it should not be used as real financial reporting.
