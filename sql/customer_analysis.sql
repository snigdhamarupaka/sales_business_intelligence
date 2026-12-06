USE northstar_retail;

-- Customer value and repeat-purchase cohorts.
WITH customer_value AS (
  SELECT c.customer_id,c.customer_name,c.segment,r.region_name,
         COUNT(DISTINCT v.order_id) AS completed_orders,
         SUM(v.net_revenue) AS revenue,SUM(v.profit) AS profit,
         MAX(v.order_date) AS last_order
  FROM customers c JOIN regions r USING(region_id)
  LEFT JOIN v_sales_lines v USING(customer_id)
  GROUP BY c.customer_id,c.customer_name,c.segment,r.region_name
)
SELECT *, CASE WHEN completed_orders >= 5 THEN 'Loyal (5+)'
               WHEN completed_orders >= 2 THEN 'Repeat (2-4)'
               WHEN completed_orders = 1 THEN 'One-time'
               ELSE 'No completed orders' END AS lifecycle_segment
FROM customer_value ORDER BY revenue DESC;

-- Segment contribution and repeat rate.
WITH per_customer AS (
  SELECT c.customer_id,c.segment,COUNT(DISTINCT v.order_id) orders,
         SUM(v.net_revenue) revenue
  FROM customers c LEFT JOIN v_sales_lines v USING(customer_id)
  GROUP BY c.customer_id,c.segment
)
SELECT segment,COUNT(*) customers,
       SUM(orders >= 2) repeat_customers,
       ROUND(SUM(orders >= 2)/COUNT(*),4) repeat_rate,
       ROUND(SUM(revenue),2) revenue,
       ROUND(SUM(revenue)/NULLIF(SUM(SUM(revenue)) OVER (),0),4) revenue_share
FROM per_customer GROUP BY segment ORDER BY revenue DESC;

-- Top customers per region using a window rank.
WITH customer_sales AS (
 SELECT r.region_name,c.customer_id,c.customer_name,SUM(v.net_revenue) revenue
 FROM customers c JOIN regions r USING(region_id)
 JOIN v_sales_lines v USING(customer_id)
 GROUP BY r.region_name,c.customer_id,c.customer_name
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (PARTITION BY region_name ORDER BY revenue DESC,customer_id) AS rn
 FROM customer_sales
)
SELECT * FROM ranked WHERE rn <= 5 ORDER BY region_name,rn;

-- Customers with spend above the overall average (subquery).
SELECT c.customer_id,c.customer_name,SUM(v.net_revenue) revenue
FROM customers c JOIN v_sales_lines v USING(customer_id)
GROUP BY c.customer_id,c.customer_name
HAVING SUM(v.net_revenue) > (
 SELECT AVG(customer_revenue) FROM (
   SELECT SUM(net_revenue) customer_revenue FROM v_sales_lines GROUP BY customer_id
 ) AS customer_totals
)
ORDER BY revenue DESC;
