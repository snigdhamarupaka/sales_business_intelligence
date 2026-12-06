# Data Dictionary

All rows are fictional synthetic data. Monetary values are in USD. The six CSV files in `raw/` are the normalized source tables; `cleaned_sales.csv` is the flattened order-detail export created by the cleaning notebook.

## Source tables

### `regions.csv` — one row per region

| Column | Meaning |
|---|---|
| `region_id` | Unique region identifier; primary key. |
| `region_name` | Region label. |
| `country` | Country represented by the region. |

### `categories.csv` — one row per product category

| Column | Meaning |
|---|---|
| `category_id` | Unique category identifier; primary key. |
| `category_name` | Category label. |

### `customers.csv` — one row per customer

| Column | Meaning |
|---|---|
| `customer_id` | Unique customer identifier; primary key. |
| `customer_name` | Fictional customer name. |
| `segment` | Customer group: Consumer, Corporate, or Small Business. |
| `region_id` | Customer's region; foreign key to `regions.region_id`. |
| `signup_date` | Customer registration date. |

### `products.csv` — one row per product

| Column | Meaning |
|---|---|
| `product_id` | Unique product identifier; primary key. |
| `product_name` | Product label. |
| `category_id` | Product category; foreign key to `categories.category_id`. |
| `unit_price` | Catalog unit price; order-line prices can vary. |
| `unit_cost` | Unit cost used in the simple profit calculation. |

### `orders.csv` — one row per order

| Column | Meaning |
|---|---|
| `order_id` | Unique order identifier; primary key. |
| `customer_id` | Ordering customer; foreign key to `customers.customer_id`. |
| `order_date` | Date the order was placed. |
| `status` | `Completed`, `Returned`, or `Cancelled`. |
| `sales_channel` | `Online`, `Store`, or `Marketplace`. |

### `order_details.csv` — one row per product line in an order

| Column | Meaning |
|---|---|
| `order_detail_id` | Unique order-line identifier; primary key. |
| `order_id` | Parent order; foreign key to `orders.order_id`. |
| `product_id` | Sold product; foreign key to `products.product_id`. |
| `quantity` | Units on the line. |
| `unit_price` | Actual unit price for this order line. |
| `unit_cost` | Unit cost for this order line. |
| `discount_pct` | Discount fraction from 0 to 1; `0.15` means 15%. |

## Cleaned export

`cleaned_sales.csv` contains one row per `order_detail_id`. It includes the source columns `order_detail_id`, `order_id`, `product_id`, `quantity`, `unit_price`, `unit_cost`, `discount_pct`, `customer_id`, `order_date`, `status`, `sales_channel`, `product_name`, `category_id`, `catalog_unit_price`, `catalog_unit_cost`, `category_name`, `customer_name`, `segment`, `region_id`, `signup_date`, `region_name`, and `country`. `catalog_unit_price` and `catalog_unit_cost` are the product table's list price and cost; `unit_price` and `unit_cost` are the values on the order line.

It also contains these calculated columns:

| Column | Meaning |
|---|---|
| `gross_revenue` | `quantity * unit_price`, before discount. |
| `net_revenue` | `quantity * unit_price * (1 - discount_pct)`. |
| `profit` | `quantity * (unit_price * (1 - discount_pct) - unit_cost)`. |
| `profit_margin` | Line profit divided by line net revenue; missing if revenue is zero. |
| `order_month` | Order date in `YYYY-MM` format. |
| `order_year` | Four-digit order year. |
| `discount_band` | One of `0-4.9%`, `5-14.9%`, `15-24.9%`, or `25%+`, with boundaries `[0,.05)`, `[.05,.15)`, `[.15,.25)`, and `[.25,1]`. |
| `is_realized` | True when the parent order status is `Completed`. |
| `realized_revenue` | Net revenue for completed orders; zero otherwise. |
| `realized_profit` | Profit for completed orders; zero otherwise. |

The export also retains source IDs and descriptive columns to make it convenient for charting and Power BI. Only completed orders contribute to realized sales KPIs; returned and cancelled orders remain available for operational counts.
