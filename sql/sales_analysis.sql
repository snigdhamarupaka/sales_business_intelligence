USE northstar_retail;

-- 1. What are realized revenue, profit, margin, and average order value?
SELECT
    SUM(net_revenue) AS total_revenue,
    SUM(profit) AS total_profit,
    SUM(profit) / NULLIF(SUM(net_revenue), 0) AS profit_margin,
    SUM(net_revenue) / NULLIF(COUNT(DISTINCT order_id), 0) AS average_order_value
FROM sales_lines
WHERE status = 'Completed';

-- 2. How many completed orders, total customers, and completed customers are there?
SELECT
    (SELECT COUNT(DISTINCT order_id)
     FROM sales_lines
     WHERE status = 'Completed') AS completed_orders,
    (SELECT COUNT(*) FROM customers) AS total_customers,
    (SELECT COUNT(DISTINCT customer_id)
     FROM sales_lines
     WHERE status = 'Completed') AS completed_customers;

-- 3. What is the average order value when line revenue is rolled up per order?
WITH order_totals AS (
    SELECT order_id, SUM(net_revenue) AS order_revenue
    FROM sales_lines
    WHERE status = 'Completed'
    GROUP BY order_id
)
SELECT AVG(order_revenue) AS average_order_value
FROM order_totals;

-- 4. How does realized revenue change month by month?
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS sales_month,
    SUM(net_revenue) AS revenue,
    SUM(profit) AS profit
FROM sales_lines
WHERE status = 'Completed'
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY sales_month;

-- 5. What are the yearly revenue and profit totals?
SELECT
    YEAR(order_date) AS sales_year,
    SUM(net_revenue) AS revenue,
    SUM(profit) AS profit
FROM sales_lines
WHERE status = 'Completed'
GROUP BY YEAR(order_date)
ORDER BY sales_year;

-- 6. Which product categories generate the most realized revenue?
SELECT
    c.category_name,
    SUM(sl.net_revenue) AS revenue,
    SUM(sl.profit) AS profit
FROM sales_lines AS sl
INNER JOIN products AS p ON p.product_id = sl.product_id
INNER JOIN categories AS c ON c.category_id = p.category_id
WHERE sl.status = 'Completed'
GROUP BY c.category_id, c.category_name
ORDER BY revenue DESC;

-- 7. Which five products have the highest realized revenue?
SELECT
    p.product_name,
    SUM(sl.net_revenue) AS revenue,
    SUM(sl.profit) AS profit
FROM sales_lines AS sl
INNER JOIN products AS p ON p.product_id = sl.product_id
WHERE sl.status = 'Completed'
GROUP BY p.product_id, p.product_name
ORDER BY revenue DESC
LIMIT 5;

-- 8. Which regions generate the most profit?
SELECT
    r.region_name,
    SUM(sl.net_revenue) AS revenue,
    SUM(sl.profit) AS profit,
    SUM(sl.profit) / NULLIF(SUM(sl.net_revenue), 0) AS profit_margin
FROM sales_lines AS sl
INNER JOIN customers AS cu ON cu.customer_id = sl.customer_id
INNER JOIN regions AS r ON r.region_id = cu.region_id
WHERE sl.status = 'Completed'
GROUP BY r.region_id, r.region_name
ORDER BY profit DESC;

-- 9. How do customer segments compare on revenue, profit, and orders?
SELECT
    cu.segment,
    SUM(sl.net_revenue) AS revenue,
    SUM(sl.profit) AS profit,
    COUNT(DISTINCT sl.order_id) AS completed_orders
FROM sales_lines AS sl
INNER JOIN customers AS cu ON cu.customer_id = sl.customer_id
WHERE sl.status = 'Completed'
GROUP BY cu.segment
ORDER BY revenue DESC;

-- 10. Which customers placed at least two completed orders?
WITH customer_orders AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS completed_orders
    FROM sales_lines
    WHERE status = 'Completed'
    GROUP BY customer_id
)
SELECT
    cu.customer_id,
    cu.customer_name,
    co.completed_orders
FROM customer_orders AS co
INNER JOIN customers AS cu ON cu.customer_id = co.customer_id
WHERE co.completed_orders >= 2
ORDER BY co.completed_orders DESC, cu.customer_id;

-- 11. How does each shared discount band compare on revenue and weighted margin?
SELECT
    CASE
        WHEN discount_pct < 0.05 THEN '0-4.9%'
        WHEN discount_pct < 0.15 THEN '5-14.9%'
        WHEN discount_pct < 0.25 THEN '15-24.9%'
        ELSE '25%+'
    END AS discount_band,
    SUM(net_revenue) AS revenue,
    SUM(profit) AS profit,
    SUM(profit) / NULLIF(SUM(net_revenue), 0) AS profit_margin
FROM sales_lines
WHERE status = 'Completed'
GROUP BY discount_band
ORDER BY MIN(discount_pct);

-- 12. What is the year-over-year change in realized revenue?
WITH yearly_revenue AS (
    SELECT YEAR(order_date) AS sales_year, SUM(net_revenue) AS revenue
    FROM sales_lines
    WHERE status = 'Completed'
    GROUP BY YEAR(order_date)
),
year_comparison AS (
    SELECT
        sales_year,
        revenue,
        LAG(revenue) OVER (ORDER BY sales_year) AS previous_year_revenue
    FROM yearly_revenue
)
SELECT
    sales_year,
    revenue,
    previous_year_revenue,
    (revenue - previous_year_revenue) / NULLIF(previous_year_revenue, 0) AS yoy_growth
FROM year_comparison
ORDER BY sales_year;

-- 13. How many orders were returned or cancelled?
SELECT
    status,
    COUNT(DISTINCT order_id) AS order_count
FROM orders
WHERE status IN ('Returned', 'Cancelled')
GROUP BY status
ORDER BY status;

-- 14. What is the order count and share for each order status?
SELECT
    status,
    COUNT(*) AS order_count,
    COUNT(*) / (SELECT COUNT(*) FROM orders) AS order_share
FROM orders
GROUP BY status
ORDER BY order_count DESC;

-- 15. Which purchasing customers exceed the average revenue of purchasing customers?
WITH customer_revenue AS (
    SELECT customer_id, SUM(net_revenue) AS revenue
    FROM sales_lines
    WHERE status = 'Completed'
    GROUP BY customer_id
)
SELECT
    cu.customer_name,
    cr.revenue
FROM customer_revenue AS cr
INNER JOIN customers AS cu ON cu.customer_id = cr.customer_id
WHERE cr.revenue > (SELECT AVG(revenue) FROM customer_revenue)
ORDER BY cr.revenue DESC;

-- 16. Which categories have more than $100,000 in realized revenue?
SELECT
    c.category_name,
    SUM(sl.net_revenue) AS revenue
FROM sales_lines AS sl
INNER JOIN products AS p ON p.product_id = sl.product_id
INNER JOIN categories AS c ON c.category_id = p.category_id
WHERE sl.status = 'Completed'
GROUP BY c.category_name
HAVING SUM(sl.net_revenue) > 100000
ORDER BY revenue DESC;

-- 17. How do regions rank by realized profit?
WITH regional_profit AS (
    SELECT r.region_name, SUM(sl.profit) AS profit
    FROM sales_lines AS sl
    INNER JOIN customers AS cu ON cu.customer_id = sl.customer_id
    INNER JOIN regions AS r ON r.region_id = cu.region_id
    WHERE sl.status = 'Completed'
    GROUP BY r.region_name
)
SELECT
    region_name,
    profit,
    RANK() OVER (ORDER BY profit DESC) AS profit_rank
FROM regional_profit
ORDER BY profit_rank;

-- 18. How does monthly realized revenue vary by sales channel?
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS sales_month,
    sales_channel,
    SUM(net_revenue) AS revenue
FROM sales_lines
WHERE status = 'Completed'
GROUP BY DATE_FORMAT(order_date, '%Y-%m'), sales_channel
ORDER BY sales_month, sales_channel;
