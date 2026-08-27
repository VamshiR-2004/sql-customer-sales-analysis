-- ============================================================
-- 05_window_functions.sql
-- Window functions: ranking, running totals, month-over-month growth
-- ============================================================

-- Q1: Rank customers by total revenue — overall, and within their own region
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name, c.region,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.region
)
SELECT
    customer_id, customer_name, region,
    ROUND(total_revenue, 2) AS total_revenue,
    RANK() OVER (ORDER BY total_revenue DESC) AS overall_rank,
    RANK() OVER (PARTITION BY region ORDER BY total_revenue DESC) AS rank_in_region
FROM customer_revenue
ORDER BY overall_rank;

-- Q2: Running total of monthly revenue (cumulative revenue over time)
WITH monthly AS (
    SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS year_month,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY year_month
)
SELECT
    year_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(SUM(revenue) OVER (ORDER BY year_month), 2) AS running_total
FROM monthly
ORDER BY year_month;

-- Q3: Month-over-month growth % using LAG() to look at the prior row
WITH monthly AS (
    SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS year_month,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY year_month
)
SELECT
    year_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(LAG(revenue) OVER (ORDER BY year_month), 2) AS prior_month_revenue,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month))
        / LAG(revenue) OVER (ORDER BY year_month),
    1) AS mom_growth_pct
FROM monthly
ORDER BY year_month;

-- Q4: Each customer's most recent order (ROW_NUMBER to pick "latest per group")
WITH ranked_orders AS (
    SELECT
        o.order_id, o.customer_id, o.order_date,
        ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.order_date DESC) AS rn
    FROM orders o
)
SELECT customer_id, order_id, order_date
FROM ranked_orders
WHERE rn = 1
ORDER BY customer_id;

-- Q5: Top 5 products per category by revenue (DENSE_RANK, common "Top-N per group" pattern)
WITH product_revenue AS (
    SELECT p.product_id, p.product_name, p.category,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.product_id, p.product_name, p.category
),
ranked AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS category_rank
    FROM product_revenue
)
SELECT product_id, product_name, category, ROUND(revenue,2) AS revenue, category_rank
FROM ranked
WHERE category_rank <= 3
ORDER BY category, category_rank;
