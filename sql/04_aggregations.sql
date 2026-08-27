-- ============================================================
-- 04_aggregations.sql
-- GROUP BY / HAVING: revenue trends and category/region performance
-- ============================================================

-- Q1: Monthly revenue trend across the full 2-year window
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS year_month,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
    COUNT(DISTINCT o.order_id) AS order_count
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY year_month
ORDER BY year_month;

-- Q2: Region revenue, year over year (surfaces the regional trend)
SELECT
    c.region,
    YEAR(o.order_date) AS year,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.region, year
ORDER BY c.region, year;

-- Q3: Category performance — revenue and units sold
SELECT
    p.category,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
    SUM(oi.quantity) AS units_sold
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- Q4: Segments generating over $30,000 in total revenue (HAVING filters the aggregate)
SELECT
    c.segment,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
    COUNT(DISTINCT c.customer_id) AS customer_count
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.segment
HAVING SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) > 30000
ORDER BY revenue DESC;
