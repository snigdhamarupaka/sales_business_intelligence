USE northstar_retail;

-- Regional revenue, profit and margin; compare against the company baseline.
WITH regional AS (
 SELECT r.region_name,SUM(v.net_revenue) revenue,SUM(v.profit) profit,
        COUNT(DISTINCT v.order_id) orders
 FROM regions r LEFT JOIN customers c USING(region_id)
 LEFT JOIN v_sales_lines v USING(customer_id)
 GROUP BY r.region_name
)
SELECT *, ROUND(profit/NULLIF(revenue,0),4) margin,
       ROUND(revenue/NULLIF(SUM(revenue) OVER (),0),4) revenue_share,
       RANK() OVER (ORDER BY profit DESC) profit_rank
FROM regional ORDER BY profit_rank;

-- Product trend: compare most recent full year with prior full year and rank.
WITH yearly_product AS (
 SELECT p.product_id,p.product_name,YEAR(v.order_date) sales_year,
        SUM(v.net_revenue) revenue
 FROM products p LEFT JOIN v_sales_lines v USING(product_id)
 GROUP BY p.product_id,p.product_name,YEAR(v.order_date)
), pivoted AS (
 SELECT product_id,product_name,
        SUM(CASE WHEN sales_year=2025 THEN revenue ELSE 0 END) revenue_2025,
        SUM(CASE WHEN sales_year=2024 THEN revenue ELSE 0 END) revenue_2024
 FROM yearly_product GROUP BY product_id,product_name
)
SELECT *,ROUND((revenue_2025-revenue_2024)/NULLIF(revenue_2024,0),4) yoy_growth,
       RANK() OVER (ORDER BY (revenue_2025-revenue_2024)/NULLIF(revenue_2024,0)) decline_rank
FROM pivoted WHERE revenue_2024 > 0 ORDER BY yoy_growth;

-- Discount sensitivity: weighted margin and realized profit by discount band.
SELECT ROUND(discount_pct*20)/20 AS discount_bucket,
       COUNT(*) AS line_count,SUM(quantity) AS units,
       ROUND(SUM(net_revenue),2) revenue,ROUND(SUM(profit),2) profit,
       ROUND(SUM(profit)/NULLIF(SUM(net_revenue),0),4) margin
FROM v_sales_lines
GROUP BY ROUND(discount_pct*20)/20 ORDER BY discount_bucket;

-- Returned/cancelled order rates are operational KPIs, separate from sales.
SELECT status,COUNT(*) orders,
       ROUND(COUNT(*)/SUM(COUNT(*)) OVER (),4) order_share
FROM orders GROUP BY status ORDER BY orders DESC;
