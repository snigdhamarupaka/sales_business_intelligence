# Power BI Implementation Specification

The Power BI Desktop executable is not installed in the authoring environment, so no `.pbix` or purported completed-dashboard screenshots are included. Import `dataset\processed\*.csv` after running `python -m src.analysis`; use the one-row-per-order-detail `sales_fact.csv` and dimensions below.

## Model and shared definitions

Use a star model: `sales_fact` joins many-to-one to `customers`, `products`, and `orders`; join product category and customer region labels in the supplied fact or normalize them into dimension tables. Relate a marked, continuous `Date` table to `sales_fact[order_date]` (one-to-many, single direction). Keep `orders` at order grain for return/cancel counts to avoid counting detail rows. The measure definitions in `measures.dax` restrict realized sales to `Completed`. Monetary columns use USD; revenue and profit use line values, not overhead.

## Pages

1. **Executive Overview:** cards for Revenue, Profit, Completed Orders, AOV and Profit Margin; monthly revenue line with drill hierarchy Year > Quarter > Month; revenue/profit trend; slicers for date, region, segment, channel.
2. **Sales Analysis:** monthly revenue and MoM %, category revenue/profit combo; top products ranked by revenue; product table with YoY and margin; slicers for category, product and channel.
3. **Customer Analysis:** segment revenue/share, repeat-customer rate, top 10 customers, customer table with completed orders and realized value; slicers for segment, signup date and region.
4. **Regional Analysis:** revenue and profit by region, margin comparison, region x category matrix, map optional (all locations are synthetic US regions); region and date slicers.

Use drill-through to product/customer/region detail, tooltip pages for profit and margin, and consistent number formats. Never sum order IDs; use distinct counts.
