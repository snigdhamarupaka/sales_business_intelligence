# Northstar Retail Sales Analysis

A beginner-to-intermediate portfolio project demonstrating practical sales analysis with Python, MySQL, and a manually built Power BI dashboard.

## Business problem

Retail teams need a consistent view of revenue, profit, products, regions, customer segments, and discounts. This project uses connected order and product data to answer those questions and explain the results in business terms.

## Dataset

All records are **synthetic** and were generated for this portfolio project; no real customer data or external dataset is used. Six CSVs in `dataset/raw/` represent regions, categories, customers, products, orders, and order details. The original reproducible generator is preserved in `archive/generator/`.

The source covers 500 fictional customers, 50 products, 9,000 orders, and 12,665 order-detail rows from 2021 through 2025. See [the data dictionary](dataset/data_dictionary.md) for all columns and relationships.

## Project workflow

1. Review the source tables and their quality in `python/data_cleaning.ipynb`.
2. Join the tables, calculate sales measures, and export `dataset/cleaned_sales.csv`.
3. Explore sales patterns and create charts in `python/exploratory_data_analysis.ipynb`.
4. Load the raw tables into MySQL and run `sql/schema.sql` followed by `sql/sales_analysis.sql`.
5. Build the single-page Power BI dashboard manually using [the dashboard guide](powerbi/dashboard_guide.md).
6. Review evidence-based findings in [the business insights report](reports/business_insights.md).

## Data cleaning and KPI definitions

The cleaning notebook checks dimensions, types, missing values, duplicate rows and keys, valid statuses, quantities, and discount bounds. It converts date and numeric columns, joins the relational tables, and exports one row per order detail. The included raw data has no missing values or duplicate rows; the notebook reports those results rather than claiming any were removed.

- Gross revenue = quantity × unit price
- Net revenue = quantity × unit price × (1 − discount)
- Profit = quantity × (unit price × (1 − discount) − unit cost)
- Realized revenue and profit include only `Completed` orders.
- Profit margin = realized profit ÷ realized revenue.
- Average order value = realized revenue ÷ distinct completed orders.

Discounts are fractions (for example, `0.15` means 15%). The shared analysis bands are `[0, 0.05)`, `[0.05, 0.15)`, `[0.15, 0.25)`, and `[0.25, 1]`. Returns and cancellations are counted separately, not treated as partial refunds.

## SQL analysis

`sql/schema.sql` creates the MySQL 8 tables, keys, constraints, and a line-level sales view. `sql/sales_analysis.sql` contains 18 commented business queries using joins, aggregation, filters, subqueries, CTEs, and window functions. MySQL was not available in the authoring environment, so these scripts are provided but have not been executed against a server.

## Exploratory analysis

The EDA notebook uses Pandas, NumPy, Matplotlib, and Seaborn for summary statistics, sales trends, category and regional performance, products, segments, discounts, and numeric correlations. Each chart is accompanied by a result calculated from the included data.

## Dashboard status

The DAX measures and step-by-step single-page dashboard instructions are included. **The dashboard itself is pending manual creation in Power BI Desktop.** Power BI Desktop was unavailable; this repository does not include a fabricated `.pbix` or screenshots.

## Findings and recommendations

The data shows $2,712,470.16 in completed-order revenue, $1,216,697.16 in profit, 8,354 completed orders, a 44.9% profit margin, and a $324.69 average order value. Fitness has the highest category revenue, North has the highest regional profit, and Consumer has the highest segment revenue. Higher discount bands have lower weighted margins in this synthetic dataset. Full results, caveats, and recommendations are in [reports/business_insights.md](reports/business_insights.md).

These are descriptive results from generated data, not evidence about a real retailer or proof that discounts caused a change in profit.

## Archived work

The original dataset generator, previous automated pipeline, extra SQL, old processed exports, Tableau specification, earlier Power BI specification, and test harness are retained under `archive/` for reference. They are not required for the main workflow.

## Technologies

Python 3, Jupyter, Pandas, NumPy, Matplotlib, Seaborn, MySQL 8, Power BI Desktop, and DAX.

## Run the project

From the repository root in PowerShell:

```powershell
python -m pip install -r requirements.txt
jupyter notebook
```

Run `python/data_cleaning.ipynb` first to create `dataset/cleaned_sales.csv`, then run `python/exploratory_data_analysis.ipynb`.

For MySQL, run `sql/schema.sql` in MySQL 8, then import the six `dataset/raw/` CSV files in this order using MySQL Workbench's table import wizard: regions, categories, customers, products, orders, and order_details. Match the CSV headers to the schema columns. Then run `sql/sales_analysis.sql`. The SQL has not been server-tested in this environment.

## Limitations

The records are synthetic and reflect assumptions built into the generator. Profit excludes overhead, shipping, taxes, and return recovery. Returns and cancellations are order-level statuses. Power BI and MySQL execution remain manual validation steps.
