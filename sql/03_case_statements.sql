-- ============================================================
-- 03_case_statements.sql
-- CASE expressions: business-rule bucketing
-- ============================================================

-- Q1: Customer value tiering based on lifetime revenue
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name
)
SELECT
    customer_id,
    customer_name,
    total_revenue,
    CASE
        WHEN total_revenue >= 1000 THEN 'High Value'
        WHEN total_revenue >= 400  THEN 'Medium Value'
        ELSE 'Low Value'
    END AS value_tier
FROM customer_revenue
ORDER BY total_revenue DESC;

-- Q2: Count and revenue contribution of each value tier (CASE + aggregation)
WITH customer_revenue AS (
    SELECT c.customer_id,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id
),
tiered AS (
    SELECT customer_id, total_revenue,
        CASE
            WHEN total_revenue >= 1000 THEN 'High Value'
            WHEN total_revenue >= 400  THEN 'Medium Value'
            ELSE 'Low Value'
        END AS value_tier
    FROM customer_revenue
)
SELECT
    value_tier,
    COUNT(*) AS customer_count,
    ROUND(SUM(total_revenue), 2) AS tier_revenue,
    ROUND(100.0 * SUM(total_revenue) / (SELECT SUM(total_revenue) FROM tiered), 1) AS pct_of_total_revenue
FROM tiered
GROUP BY value_tier
ORDER BY tier_revenue DESC;

-- Q3: Order size categorization (CASE without a CTE — applied directly per line item)
SELECT
    oi.order_item_id,
    oi.quantity,
    oi.unit_price,
    ROUND(oi.quantity * oi.unit_price * (1 - oi.discount), 2) AS line_revenue,
    CASE
        WHEN oi.quantity * oi.unit_price * (1 - oi.discount) >= 200 THEN 'Large'
        WHEN oi.quantity * oi.unit_price * (1 - oi.discount) >= 50  THEN 'Medium'
        ELSE 'Small'
    END AS line_size
FROM order_items oi
ORDER BY line_revenue DESC;
