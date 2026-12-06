CREATE DATABASE IF NOT EXISTS northstar_retail
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE northstar_retail;

CREATE TABLE regions (
    region_id TINYINT UNSIGNED PRIMARY KEY,
    region_name VARCHAR(40) NOT NULL UNIQUE,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE categories (
    category_id TINYINT UNSIGNED PRIMARY KEY,
    category_name VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE customers (
    customer_id INT UNSIGNED PRIMARY KEY,
    customer_name VARCHAR(120) NOT NULL,
    segment VARCHAR(40) NOT NULL,
    region_id TINYINT UNSIGNED NOT NULL,
    signup_date DATE NOT NULL,
    CONSTRAINT fk_customers_region FOREIGN KEY (region_id) REFERENCES regions(region_id)
);

CREATE TABLE products (
    product_id SMALLINT UNSIGNED PRIMARY KEY,
    product_name VARCHAR(120) NOT NULL,
    category_id TINYINT UNSIGNED NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    unit_cost DECIMAL(12,2) NOT NULL,
    CONSTRAINT chk_product_price CHECK (unit_price >= 0),
    CONSTRAINT chk_product_cost CHECK (unit_cost >= 0),
    CONSTRAINT fk_products_category FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE orders (
    order_id INT UNSIGNED PRIMARY KEY,
    customer_id INT UNSIGNED NOT NULL,
    order_date DATE NOT NULL,
    status ENUM('Completed','Returned','Cancelled') NOT NULL,
    sales_channel ENUM('Online','Store','Marketplace') NOT NULL,
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_orders_date_status (order_date, status)
);

CREATE TABLE order_details (
    order_detail_id INT UNSIGNED PRIMARY KEY,
    order_id INT UNSIGNED NOT NULL,
    product_id SMALLINT UNSIGNED NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    unit_cost DECIMAL(12,2) NOT NULL,
    discount_pct DECIMAL(5,4) NOT NULL DEFAULT 0,
    CONSTRAINT chk_detail_quantity CHECK (quantity > 0),
    CONSTRAINT chk_detail_discount CHECK (discount_pct BETWEEN 0 AND 1),
    CONSTRAINT fk_details_order FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CONSTRAINT fk_details_product FOREIGN KEY (product_id) REFERENCES products(product_id),
    INDEX idx_details_product_order (product_id, order_id)
);

-- Keep every order status in the view; filter to Completed for realized KPIs.
-- These formulas match the Python and DAX definitions and are not rounded per line.
CREATE OR REPLACE VIEW sales_lines AS
SELECT
    o.order_id,
    o.customer_id,
    o.order_date,
    o.status,
    o.sales_channel,
    od.order_detail_id,
    od.product_id,
    od.quantity,
    od.unit_price,
    od.unit_cost,
    od.discount_pct,
    od.quantity * od.unit_price AS gross_revenue,
    od.quantity * od.unit_price * (1 - od.discount_pct) AS net_revenue,
    od.quantity * (od.unit_price * (1 - od.discount_pct) - od.unit_cost) AS profit
FROM orders AS o
INNER JOIN order_details AS od ON od.order_id = o.order_id;
