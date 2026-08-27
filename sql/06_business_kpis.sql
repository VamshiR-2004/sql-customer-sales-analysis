-- ============================================================
-- 06_business_kpis.sql
-- Top-level KPIs that summarize the whole analysis
-- ============================================================

-- Q1: Headline KPIs — total revenue, total orders, average order value, active customers
SELECT
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS total_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) / COUNT(DISTINCT o.order_id),
    2) AS avg_order_value,
    COUNT(DISTINCT o.customer_id) AS active_customers
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id;

-- Q2: How many customers have never purchased (churn/acquisition-funnel signal)
SELECT COUNT(*) AS customers_never_purchased
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL;

-- Q3: Repeat purchase rate — % of customers with more than 1 order
WITH order_counts AS (
    SELECT customer_id, COUNT(*) AS order_count
    FROM orders
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers_with_orders,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS repeat_purchase_rate_pct
FROM order_counts;
