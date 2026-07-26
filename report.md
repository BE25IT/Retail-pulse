# Retail Sales Analytics Dashboard

## Executive summary

This project analyzes **18,000 synthetic retail orders** from 01 Jan 2024 to 30 Dec 2025. Total sales were **₹78.16 Cr**, with **₹14.14 Cr** estimated profit and an overall margin of **18.1%**.

## Key findings

1. **Technology** is the leading category, contributing ₹65.49 Cr in sales and ₹12.92 Cr in profit.
2. **West** is the strongest region with ₹21.99 Cr in sales across 5,092 orders.
3. **Apex Pro 14 Laptop** is the top product by sales (₹29.94 Cr).
4. Sales changed **-0.3%** from 2024 to 2025.
5. The highest-sales period was **07/2025**, generating ₹3.84 Cr.

## Recommended actions

- Protect availability and marketing investment for the leading category and region.
- Review discounting and freight costs on low-margin products before expanding promotions.
- Use the dashboard filters to compare Consumer, Corporate, and Home Office behavior before setting segment-specific targets.

## Low-profit products to review

- Focus Notebook: ₹2.85 L profit on ₹10.12 L sales
- Flexi File Binder: ₹3.48 L profit on ₹12.50 L sales
- QuickPrint Label Pack: ₹3.52 L profit on ₹14.17 L sales

## Data and method

The dataset is synthetic and reproducible. Run `python generate_data.py` to regenerate the orders, then `python analyze.py` to refresh the compact browser payload and this report. Profit is an estimate derived from product margin, discount, and freight assumptions; it is intended for learning and dashboard demonstration rather than financial reporting.
