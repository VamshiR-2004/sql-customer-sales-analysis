-- ============================================================
-- 02_ctes.sql
-- Common Table Expressions: naming reusable logic blocks
-- ============================================================

-- Q1: Revenue per customer (CTE), then filter to customers above $500 lifetime revenue
WITH customer_revenue AS (
    SELECT
        c.customer_id,
        c.customer_name,
        c.region,
        SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.region
)
SELECT *
FROM customer_revenue
WHERE total_revenue > 500
ORDER BY total_revenue DESC;

-- Q2: Two CTEs joined together — customer revenue + customer order count,
--     used to calculate each customer's own average order value
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name
),
customer_orders AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
    FROM orders
    GROUP BY customer_id
)
SELECT
    cr.customer_id,
    cr.customer_name,
    cr.total_revenue,
    co.order_count,
    ROUND(cr.total_revenue / co.order_count, 2) AS avg_order_value
FROM customer_revenue cr
JOIN customer_orders co ON cr.customer_id = co.customer_id
ORDER BY avg_order_value DESC;

-- Q3: CTE feeding a window function — top 3 customers per region by revenue
-- (CTEs and window functions are commonly combined like this)
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name, c.region,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.region
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY region ORDER BY total_revenue DESC) AS region_rank
    FROM customer_revenue
)
SELECT customer_id, customer_name, region, total_revenue, region_rank
FROM ranked
WHERE region_rank <= 3
ORDER BY region, region_rank;
