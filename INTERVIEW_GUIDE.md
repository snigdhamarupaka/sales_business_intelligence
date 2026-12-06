# Interview Guide: Northstar Retail Sales Analysis

## Explain the project simply

This project analyzes a fictional retailer's six connected CSV tables. I check the source data in Pandas, join order lines to their order, customer, product, category, and region details, calculate revenue and profit, and explore trends and segments. I also write MySQL queries for business questions and provide a guide and DAX measures for a one-page Power BI dashboard. The dataset is synthetic, so the results demonstrate analysis steps rather than real market findings.

## 30-second introduction

“I built a sales analysis project using a synthetic retail dataset with customers, products, orders, and order lines. I used Pandas to check data quality, convert types, join the tables, and calculate consistent revenue, profit, and margin measures. Then I explored monthly trends, category and region performance, customer segments, and discount bands, and wrote MySQL queries for the same questions. I prepared a single-page Power BI dashboard guide and clearly documented that the dashboard still needs to be built in Power BI Desktop.”

## Explain the SQL analysis

Run `sql/schema.sql` before `sql/sales_analysis.sql`. The schema creates the six related tables with primary keys, foreign keys, and basic value constraints. Its `sales_lines` view retains all order statuses and calculates the same line-level gross revenue, net revenue, and profit formulas as Python.

The 18 commented queries answer:

1. What are realized revenue, profit, margin, and average order value?
2. How many completed orders, total customers, and completed customers are there?
3. What is average order value after summing lines into orders?
4. How do revenue and profit change month by month?
5. What are yearly revenue and profit totals?
6. Which categories lead in revenue?
7. Which five products lead in revenue?
8. Which regions lead in profit and what are their margins?
9. How do customer segments compare?
10. Which customers placed at least two completed orders?
11. How does weighted margin compare across discount ranges?
12. What is yearly revenue growth versus the prior year?
13. How many orders were returned or cancelled?
14. What share of all orders has each status?
15. Which customers exceed average customer revenue?
16. Which categories exceed a revenue threshold?
17. How do regions rank by profit?
18. How does monthly revenue compare across sales channels?

The queries demonstrate `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `INNER JOIN`, aggregates, `CASE`, subqueries, CTEs, `RANK`, and `LAG`. Query 10 uses `COUNT(DISTINCT order_id)` because one order can have multiple detail rows. The SQL has not been run against MySQL in this environment.

## Explain the Python operations

- `pandas.read_csv` loads each source table into a DataFrame.
- `shape`, `dtypes`, `isna`, and `duplicated` help inspect dimensions, types, missing values, and duplicate records.
- `pd.to_datetime` converts date fields; `pd.to_numeric` converts measures and IDs while raising on invalid input.
- `merge` joins tables by their keys. Validation such as `many_to_one` checks expected relationship cardinality; a row-count comparison checks that joins did not drop order lines.
- Vectorized arithmetic creates revenue, profit, margin, discount bands, and completed-order-only realized measures.
- `groupby` and aggregation calculate summaries; `sort_values` identifies leaders and laggards.
- Matplotlib and Seaborn create readable charts. The notebooks calculate the numbers behind chart explanations instead of inserting unsupported conclusions.

No missing values or exact duplicate rows exist in the included raw CSVs, so the cleaning notebook reports the checks and does not claim data was removed.

## KPI formulas

For each order-detail row:

- Gross revenue = `quantity * unit_price`
- Net revenue = `quantity * unit_price * (1 - discount_pct)`
- Profit = `quantity * (unit_price * (1 - discount_pct) - unit_cost)`
- Line margin = `profit / net_revenue` when net revenue is nonzero

For completed orders only:

- Total revenue = sum of line net revenue
- Total profit = sum of line profit
- Profit margin = total profit / total revenue
- Average order value = total revenue / distinct completed order count

The discount fraction uses four mutually exclusive bands: `[0, .05)`, `[.05, .15)`, `[.15, .25)`, and `[.25, 1]`. Margin is calculated from summed profit divided by summed revenue, not as the average of line margins. Returned and cancelled orders are excluded from realized sales KPIs and counted separately.

## Power BI and DAX concepts

The manual model uses one-to-many relationships from Regions to Customers, Categories to Products, Customers to Orders, Orders to Order Details, and Products to Order Details. A Date table filters Orders. These relationships allow region, category, customer segment, and date slicers to filter sales lines.

`SUMX` evaluates revenue or profit for each detail row. `CALCULATE` applies the `Completed` status filter. `DISTINCTCOUNT` counts orders without counting each product line as a separate order. `DIVIDE` safely calculates margin and average order value. The dashboard guide lists each visual and all four slicers.

The dashboard is not implemented yet; Power BI Desktop is needed to build and validate it.

## Likely interview questions

**Why did you use multiple related tables?**

The source is relational: customers place orders, orders contain lines, lines reference products, and dimensions provide region and category labels. Joining by IDs preserves that structure and makes relationships explicit.

**Why filter revenue to completed orders?**

The project defines realized sales as completed orders. Returned and cancelled orders remain available for operational counts but are not treated as realized revenue or profit.

**Why use distinct order counts?**

An order can contain multiple order-detail lines. Counting rows would overstate orders; `COUNT(DISTINCT order_id)` counts the business entity.

**Why is profit margin not the average of line margins?**

An average of percentages weights small and large lines equally. Total profit divided by total revenue gives the revenue-weighted margin used consistently here.

**Did you remove missing or duplicate data?**

No. The included raw tables have no missing values or exact duplicate rows. I report those checks and only convert types and validate the expected constraints.

**What does a 15% discount look like in the data?**

It is stored as the decimal fraction `0.15`; net revenue multiplies gross line sales by `1 - discount_pct`.

**What are the limitations of the findings?**

The data is synthetic, and the generator intentionally encodes some patterns. Profit excludes overhead and the return data is order-level, so the results are suitable for demonstrating analysis, not making claims about a real market.

**What would you do before recommending a promotion?**

Check margin, product mix, stock, and customer behavior. A comparison between discount groups is observational and does not prove a discount caused an outcome; a controlled test would be needed to estimate causality.

**Which parts are complete and which are pending?**

The notebooks, cleaned CSV, SQL scripts, DAX measures, dashboard instructions, and findings are included. SQL server execution and the interactive Power BI report need manual validation/building because the tools were unavailable.

## Practice exercises

1. Change the category revenue chart to show profit margin as a percentage.
2. Add a check for duplicate primary keys in every raw table.
3. Add a query for the top five products by profit, not revenue.
4. Compare the number of completed customers in Python and SQL.
5. Change the discount chart to show weighted margin and explain why it differs from average line margin.
6. Add a visual-level filter to show only one year, then verify the slicer interactions.
7. Pick one returned order and explain why it contributes to returned-order counts but not realized revenue.
8. Modify a chart title and axis labels, then rerun the EDA notebook from top to bottom.
