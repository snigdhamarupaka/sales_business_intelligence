USE northstar_retail;

-- Executive KPIs with an explicit realized-sales definition.
SELECT ROUND(SUM(net_revenue),2) AS revenue, ROUND(SUM(profit),2) AS profit,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(net_revenue)/NULLIF(COUNT(DISTINCT order_id),0),2) AS average_order_value,
       ROUND(SUM(profit)/NULLIF(SUM(net_revenue),0),4) AS profit_margin
FROM v_sales_lines;

-- Revenue and margin by category; LEFT JOIN retains categories with no sales.
SELECT c.category_name, ROUND(COALESCE(SUM(v.net_revenue),0),2) AS revenue,
       ROUND(COALESCE(SUM(v.profit),0),2) AS profit,
       ROUND(SUM(v.profit)/NULLIF(SUM(v.net_revenue),0),4) AS margin
FROM categories c
LEFT JOIN products p ON p.category_id = c.category_id
LEFT JOIN v_sales_lines v ON v.product_id = p.product_id
GROUP BY c.category_id, c.category_name
ORDER BY revenue DESC;

-- Monthly trend, running revenue and month-over-month change.
WITH monthly AS (
  SELECT DATE_FORMAT(order_date,'%Y-%m-01') AS month_start,
         SUM(net_revenue) AS revenue, SUM(profit) AS profit
  FROM v_sales_lines GROUP BY DATE_FORMAT(order_date,'%Y-%m-01')
), compared AS (
  SELECT month_start, revenue, profit,
         LAG(revenue) OVER (ORDER BY month_start) AS prior_month,
         SUM(revenue) OVER (ORDER BY month_start ROWS UNBOUNDED PRECEDING) AS running_revenue
  FROM monthly
)
SELECT month_start, ROUND(revenue,2) AS revenue,
       ROUND(prior_month,2) AS prior_month,
       ROUND((revenue-prior_month)/NULLIF(prior_month,0),4) AS mom_growth,
       ROUND(running_revenue,2) AS running_revenue
FROM compared ORDER BY month_start;

-- Year-over-year revenue and growth; first year has no comparison.
WITH yearly AS (
  SELECT YEAR(order_date) AS sales_year, SUM(net_revenue) AS revenue
  FROM v_sales_lines GROUP BY YEAR(order_date)
)
SELECT sales_year, ROUND(revenue,2) AS revenue,
       ROUND(LAG(revenue) OVER (ORDER BY sales_year),2) AS prior_year_revenue,
       ROUND((revenue-LAG(revenue) OVER (ORDER BY sales_year)) /
             NULLIF(LAG(revenue) OVER (ORDER BY sales_year),0),4) AS yoy_growth
FROM yearly ORDER BY sales_year;

-- Top product rankings with deterministic tie-break ordering.
WITH product_sales AS (
  SELECT p.product_id,p.product_name,c.category_name,
         SUM(v.net_revenue) revenue,SUM(v.profit) profit
  FROM products p JOIN categories c USING(category_id)
  LEFT JOIN v_sales_lines v USING(product_id)
  GROUP BY p.product_id,p.product_name,c.category_name
)
SELECT *, RANK() OVER (ORDER BY revenue DESC) revenue_rank,
       DENSE_RANK() OVER (ORDER BY profit DESC) profit_rank,
       ROW_NUMBER() OVER (ORDER BY revenue DESC, product_id) row_num
FROM product_sales ORDER BY revenue_rank, product_id;

-- Discount band profitability: line-level discount and margin weighting.
SELECT CASE WHEN discount_pct < .05 THEN '0-4.9%'
            WHEN discount_pct < .15 THEN '5-14.9%'
            WHEN discount_pct < .25 THEN '15-24.9%' ELSE '25%+' END discount_band,
       COUNT(*) AS lines, ROUND(SUM(net_revenue),2) AS revenue,
       ROUND(SUM(profit),2) AS profit,
       ROUND(SUM(profit)/NULLIF(SUM(net_revenue),0),4) AS margin
FROM v_sales_lines GROUP BY discount_band ORDER BY MIN(discount_pct);

-- HAVING filters categories whose realized revenue exceeds $100,000.
SELECT c.category_name, SUM(v.net_revenue) AS revenue
FROM v_sales_lines v JOIN products p USING(product_id)
JOIN categories c USING(category_id)
GROUP BY c.category_name HAVING SUM(v.net_revenue) > 100000
ORDER BY revenue DESC;
