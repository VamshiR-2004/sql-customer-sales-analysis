-- ============================================================
-- 01_joins.sql
-- Multi-table JOINs: building full order/customer/product detail
-- ============================================================

-- Q1: Full order line detail — customer, product, and revenue per line item
-- Chains 4 tables: customers -> orders -> order_items -> products
SELECT
    o.order_id,
    c.customer_name,
    c.region,
    p.product_name,
    p.category,
    oi.quantity,
    oi.unit_price,
    oi.discount,
    ROUND(oi.quantity * oi.unit_price * (1 - oi.discount), 2) AS line_revenue
FROM orders o
JOIN customers c   ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p    ON oi.product_id = p.product_id
ORDER BY o.order_id;

-- Q2: Customers who have never placed an order (LEFT JOIN + IS NULL pattern)
SELECT c.customer_id, c.customer_name, c.region, c.signup_date
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL;

-- Q3: Products that have never been ordered (LEFT JOIN from the other side)
SELECT p.product_id, p.product_name, p.category
FROM products p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
WHERE oi.order_item_id IS NULL;

-- Q4: Self-contained per-order summary (aggregation layered on top of the join)
SELECT
    o.order_id,
    c.customer_name,
    o.order_date,
    COUNT(oi.order_item_id) AS line_item_count,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS order_total
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, c.customer_name, o.order_date
ORDER BY order_total DESC;
