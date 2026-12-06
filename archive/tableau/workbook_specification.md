# Tableau Implementation Specification

Tableau Desktop is not installed in the authoring environment, so this project does not claim a completed `.twb/.twbx` or use screenshots as a substitute. Connect Tableau to `dataset\processed\sales_fact.csv`; optionally add the dimensions from the same directory. It is the same generated fact source used for Power BI and Python.

## Data source and calculations

Use `[order_date]` as Date and set the relationship on order ID only for order-level return metrics; avoid joining Orders as a physical one-to-many table when counting orders. Create these calculated fields:

```text
Revenue = IF [status] = "Completed" THEN [net_revenue] END
Profit = IF [status] = "Completed" THEN [profit] END
Completed Orders = COUNTD(IF [status] = "Completed" THEN [order_id] END)
Average Order Value = SUM([Revenue]) / [Completed Orders]
Profit Margin = SUM([Profit]) / SUM([Revenue])
```

## Required sheets and dashboards

1. **Executive Sales:** KPI text tiles (Revenue, Profit, Completed Orders, AOV, Margin), monthly revenue line, category revenue bars; date/region/segment/channel filters.
2. **Regional Performance:** region revenue/profit bars, margin dot plot, region-by-category heatmap; region filter and date range.
3. **Product Profitability:** product revenue vs profit scatter, category color, product rank table with YoY; category and date filters.
4. **Customer Segmentation:** segment revenue/share bars, repeat order distribution, top-customer table; segment and region filters.

Place the sheets on dashboards with filter actions and tooltips containing both revenue and profit. These instructions are a reproducible workbook build guide, not a claim that the workbook file exists.
