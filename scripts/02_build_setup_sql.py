"""
Builds sql/00_setup_schema_and_data.sql — a MySQL-compatible script that
creates the 4 tables and inserts all generated data. This is the file the
user runs first in MySQL Workbench before running any analysis query.
"""
import pandas as pd

DATA = "/home/claude/sql_project/data"
OUT = "/home/claude/sql_project/sql/00_setup_schema_and_data.sql"

customers = pd.read_csv(f"{DATA}/customers.csv")
products = pd.read_csv(f"{DATA}/products.csv")
orders = pd.read_csv(f"{DATA}/orders.csv")
order_items = pd.read_csv(f"{DATA}/order_items.csv")

def esc(v):
    if pd.isna(v):
        return "NULL"
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return str(v)

def build_inserts(df, table, cols, batch_size=200):
    lines = []
    values_batches = []
    current_batch = []
    for _, row in df.iterrows():
        vals = "(" + ", ".join(esc(row[c]) for c in cols) + ")"
        current_batch.append(vals)
        if len(current_batch) >= batch_size:
            values_batches.append(current_batch)
            current_batch = []
    if current_batch:
        values_batches.append(current_batch)

    for batch in values_batches:
        lines.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n" + ",\n".join(batch) + ";")
    return "\n\n".join(lines)

sql = []
sql.append("""-- ============================================================
-- SQL-Based Customer & Sales Analysis — Setup Script
-- Creates: customers, products, orders, order_items
-- Run this FIRST in MySQL Workbench before any analysis query.
-- Safe to re-run: drops tables first if they already exist.
-- ============================================================

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

-- ------------------------------------------------------------
-- 1. customers
-- ------------------------------------------------------------
CREATE TABLE customers (
    customer_id   INT PRIMARY KEY,
    customer_name VARCHAR(80),
    region        VARCHAR(20),
    segment       VARCHAR(20),
    signup_date   DATE
);
""")
sql.append(build_inserts(customers, "customers", ["customer_id","customer_name","region","segment","signup_date"]))

sql.append("""
-- ------------------------------------------------------------
-- 2. products
-- ------------------------------------------------------------
CREATE TABLE products (
    product_id   INT PRIMARY KEY,
    product_name VARCHAR(80),
    category     VARCHAR(30),
    unit_price   DECIMAL(10,2)
);
""")
sql.append(build_inserts(products, "products", ["product_id","product_name","category","unit_price"]))

sql.append("""
-- ------------------------------------------------------------
-- 3. orders
-- ------------------------------------------------------------
CREATE TABLE orders (
    order_id    INT PRIMARY KEY,
    customer_id INT,
    order_date  DATE,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
""")
sql.append(build_inserts(orders, "orders", ["order_id","customer_id","order_date"]))

sql.append("""
-- ------------------------------------------------------------
-- 4. order_items
-- ------------------------------------------------------------
CREATE TABLE order_items (
    order_item_id INT PRIMARY KEY,
    order_id      INT,
    product_id    INT,
    quantity      INT,
    unit_price    DECIMAL(10,2),
    discount      DECIMAL(4,2),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
""")
sql.append(build_inserts(order_items, "order_items", ["order_item_id","order_id","product_id","quantity","unit_price","discount"]))

sql.append("""
-- ------------------------------------------------------------
-- Verification
-- ------------------------------------------------------------
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items;
""")

with open(OUT, "w") as f:
    f.write("\n".join(sql))

print("Setup script written:", OUT)
print("Total size:", sum(len(s) for s in sql), "chars")
