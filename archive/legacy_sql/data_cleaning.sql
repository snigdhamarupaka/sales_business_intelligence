USE northstar_retail;

-- Audit source and key quality before analytics.
SELECT 'orders' AS table_name, COUNT(*) AS row_count,
       SUM(order_date IS NULL) AS missing_order_dates,
       SUM(status NOT IN ('Completed','Returned','Cancelled')) AS invalid_statuses
FROM orders
UNION ALL
SELECT 'order_details', COUNT(*), SUM(order_id IS NULL OR product_id IS NULL),
       SUM(quantity = 0 OR unit_price < 0 OR unit_cost < 0 OR discount_pct NOT BETWEEN 0 AND 1)
FROM order_details;

-- Identify duplicate business keys (primary keys prevent these after loading).
SELECT order_id, COUNT(*) AS copies FROM orders GROUP BY order_id HAVING COUNT(*) > 1;
SELECT order_detail_id, COUNT(*) AS copies FROM order_details
GROUP BY order_detail_id HAVING COUNT(*) > 1;

-- Inspect invalid facts before import (the schema constraints reject these).
-- Do not silently coerce invalid facts: review these rows and fix at the source.
SELECT * FROM order_details
WHERE quantity IS NULL OR quantity <= 0
   OR unit_price IS NULL OR unit_price < 0
   OR unit_cost IS NULL OR unit_cost < 0
   OR discount_pct IS NULL OR discount_pct NOT BETWEEN 0 AND 1;

-- The canonical views exclude cancelled orders from sales and exclude returned
-- orders from realized revenue/profit. Keep the statuses available for QA.
CREATE OR REPLACE VIEW v_sales_lines AS
SELECT o.order_id, o.order_date, o.customer_id, o.status, o.sales_channel,
       od.order_detail_id, od.product_id, od.quantity, od.unit_price,
       od.unit_cost, od.discount_pct,
       ROUND(od.quantity * od.unit_price * (1 - od.discount_pct), 2) AS net_revenue,
       ROUND(od.quantity * (od.unit_price * (1 - od.discount_pct) - od.unit_cost), 2) AS profit
FROM orders o
JOIN order_details od ON od.order_id = o.order_id
WHERE o.status = 'Completed';
