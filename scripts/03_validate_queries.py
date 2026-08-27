import sqlite3
import pandas as pd

DATA = "/home/claude/sql_project/data"

conn = sqlite3.connect(":memory:")
pd.read_csv(f"{DATA}/customers.csv").to_sql("customers", conn, index=False)
pd.read_csv(f"{DATA}/products.csv").to_sql("products", conn, index=False)
pd.read_csv(f"{DATA}/orders.csv").to_sql("orders", conn, index=False)
pd.read_csv(f"{DATA}/order_items.csv").to_sql("order_items", conn, index=False)
conn.commit()

def run(label, query):
    print(f"\n=== {label} ===")
    df = pd.read_sql(query, conn)
    print(df.head(15).to_string(index=False))
    return df

# ------------------------------------------------------------
# 1. JOINs — full order detail
# ------------------------------------------------------------
run("1. Order detail (multi-JOIN)", """
SELECT o.order_id, c.customer_name, c.region, p.product_name, p.category,
       oi.quantity, oi.unit_price, oi.discount,
       ROUND(oi.quantity * oi.unit_price * (1 - oi.discount), 2) AS line_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
ORDER BY o.order_id
LIMIT 15;
""")

# ------------------------------------------------------------
# 2. CTE — revenue per customer, then filter to top spenders
# ------------------------------------------------------------
run("2. CTE: customer revenue", """
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name, c.region,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue,
           COUNT(DISTINCT o.order_id) AS order_count
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.region
)
SELECT * FROM customer_revenue
WHERE total_revenue > 500
ORDER BY total_revenue DESC
LIMIT 15;
""")

# ------------------------------------------------------------
# 3. CASE — customer value tiering
# ------------------------------------------------------------
run("3. CASE: customer value tier", """
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name
)
SELECT customer_id, customer_name, total_revenue,
    CASE
        WHEN total_revenue >= 1000 THEN 'High Value'
        WHEN total_revenue >= 400  THEN 'Medium Value'
        ELSE 'Low Value'
    END AS value_tier
FROM customer_revenue
ORDER BY total_revenue DESC
LIMIT 15;
""")

run("3b. CASE tier distribution", """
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
SELECT value_tier, COUNT(*) AS customer_count, ROUND(SUM(total_revenue),2) AS tier_revenue
FROM tiered
GROUP BY value_tier
ORDER BY tier_revenue DESC;
""")

# ------------------------------------------------------------
# 4. Aggregation — monthly revenue trend, category performance
# ------------------------------------------------------------
run("4. Monthly revenue trend", """
SELECT strftime('%Y-%m', o.order_date) AS year_month,
       ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
       COUNT(DISTINCT o.order_id) AS order_count
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY year_month
ORDER BY year_month;
""")

run("4b. Region YoY revenue", """
SELECT c.region,
       strftime('%Y', o.order_date) AS year,
       ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.region, year
ORDER BY c.region, year;
""")

run("4c. Category performance", """
SELECT p.category,
       ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
       SUM(oi.quantity) AS units_sold
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC;
""")

# ------------------------------------------------------------
# 5. Window functions — ranking, running total, MoM growth
# ------------------------------------------------------------
run("5. Customer ranking (RANK/DENSE_RANK)", """
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name, c.region,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.region
)
SELECT customer_id, customer_name, region, ROUND(total_revenue,2) AS total_revenue,
       RANK() OVER (ORDER BY total_revenue DESC) AS overall_rank,
       RANK() OVER (PARTITION BY region ORDER BY total_revenue DESC) AS rank_in_region
FROM customer_revenue
ORDER BY overall_rank
LIMIT 15;
""")

run("5b. Running total of monthly revenue", """
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date) AS year_month,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY year_month
)
SELECT year_month, ROUND(revenue,2) AS revenue,
       ROUND(SUM(revenue) OVER (ORDER BY year_month), 2) AS running_total
FROM monthly
ORDER BY year_month;
""")

run("5c. Month-over-month growth (LAG)", """
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date) AS year_month,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY year_month
)
SELECT year_month, ROUND(revenue,2) AS revenue,
       ROUND(LAG(revenue) OVER (ORDER BY year_month), 2) AS prior_month_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month)) / LAG(revenue) OVER (ORDER BY year_month), 1) AS mom_growth_pct
FROM monthly
ORDER BY year_month;
""")

# ------------------------------------------------------------
# Business KPIs
# ------------------------------------------------------------
run("KPI: Total revenue, AOV, customer count", """
SELECT
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS total_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value,
    COUNT(DISTINCT o.customer_id) AS active_customers
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id;
""")

run("KPI: Customers with zero orders", """
SELECT COUNT(*) AS customers_never_purchased
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL;
""")

print("\n\nAll queries executed successfully.")
