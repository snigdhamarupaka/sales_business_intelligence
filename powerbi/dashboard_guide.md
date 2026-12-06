# Build the Single-Page Power BI Dashboard

The dashboard is a manual build task. Power BI Desktop was not available in the authoring environment, so no `.pbix` or screenshot is included.

## 1. Import the source tables

1. Open Power BI Desktop and choose **Get data > Text/CSV**.
2. Import all six CSV files from `dataset/raw/`: `regions.csv`, `categories.csv`, `customers.csv`, `products.csv`, `orders.csv`, and `order_details.csv`.
3. In Power Query, confirm IDs and quantities are whole numbers, prices/costs/discounts are decimal numbers, and `signup_date` and `order_date` are dates. Select **Close & Apply**.
4. Rename the tables in the model to `Regions`, `Categories`, `Customers`, `Products`, `Orders`, and `Order Details`.

The raw tables are normalized and small. Using them demonstrates how table relationships work; `dataset/cleaned_sales.csv` is the flattened alternative for Python and lightweight charting.

## 2. Create and check relationships

In **Model view**, create these one-to-many relationships with single-direction filtering from the dimension/parent side:

| One side | Many side |
|---|---|
| `Regions[region_id]` | `Customers[region_id]` |
| `Categories[category_id]` | `Products[category_id]` |
| `Customers[customer_id]` | `Orders[customer_id]` |
| `Orders[order_id]` | `Order Details[order_id]` |
| `Products[product_id]` | `Order Details[product_id]` |

Ensure each ID on the one side is unique. This path lets region and segment filters reach order details, while order status filters line-level revenue.

## 3. Add the date table

Choose **Modeling > New table** and create:

```DAX
Date =
CALENDAR ( MIN ( Orders[order_date] ), MAX ( Orders[order_date] ) )
```

Add these calculated columns:

```DAX
Year = YEAR ( 'Date'[Date] )
Month Number = MONTH ( 'Date'[Date] )
Month = FORMAT ( 'Date'[Date], "MMM" )
Year Month = FORMAT ( 'Date'[Date], "YYYY-MM" )
```

Sort `Date[Month]` by `Date[Month Number]`. Mark `Date` as the date table using its `Date` column, then relate `Date[Date]` (one) to `Orders[order_date]` (many).

## 4. Create the measures

Open `measures.dax` and create the measures in **Modeling > New measure**. The measures calculate net revenue and profit from order lines and filter to `Completed` orders. The shared discount bands are `[0, 0.05)`, `[0.05, 0.15)`, `[0.15, 0.25)`, and `[0.25, 1]`. To use the discount chart, create the optional `Discount Band` and `Discount Band Sort` calculated columns from the commented formulas using **Modeling > New column**, then select `Discount Band` and choose **Sort by column > Discount Band Sort**.

Format Total Revenue, Total Profit, and Average Order Value as USD currency, and Profit Margin as a percentage. Use **distinct count** for order IDs; do not sum IDs or count order-detail rows as orders.

## 5. Build one dashboard page

Use a 16:9 canvas, a clear title such as **Northstar Retail Sales Overview**, and keep visuals readable. Add these visuals:

| Visual | Fields |
|---|---|
| Five Card visuals | `[Total Revenue]`, `[Total Profit]`, `[Total Orders]` (completed orders only), `[Profit Margin]`, `[Average Order Value]` |
| Line chart | Axis `Date[Year Month]`; values `[Total Revenue]`. Sort by `Year Month`. |
| Bar chart | Axis `Categories[category_name]`; values `[Total Revenue]`. |
| Bar chart | Axis `Regions[region_name]`; values `[Total Profit]`, sorted descending. |
| Bar chart | Axis `Products[product_name]`; values `[Total Revenue]`. In the visual filter, choose **Top N**, enter 5, and apply by `[Total Revenue]`. |
| Donut or bar chart | Legend/axis `Customers[segment]`; values `[Total Revenue]`. |
| Column chart | Axis `Order Details[Discount Band]`; values `[Total Profit]`. Add `[Profit Margin]` to tooltips. Sort the band in ascending business order if required. |

The discount chart compares profit across the same ranges used in the Python and SQL analysis. A lower profit margin in a higher-discount band is an observed association, not proof that the discount alone caused the difference.

## 6. Add slicers and verify interactions

Add slicers for `Date[Year]`, `Regions[region_name]`, `Categories[category_name]`, and `Customers[segment]`. Use **Format > Edit interactions** to confirm each slicer filters all intended visuals. Test one year and one region selection, then clear selections and confirm totals return to the overall figures in `reports/business_insights.md`.

Save the completed report as a `.pbix` locally. Add genuine screenshots to `powerbi/screenshots/` only after building the dashboard in Power BI Desktop.
