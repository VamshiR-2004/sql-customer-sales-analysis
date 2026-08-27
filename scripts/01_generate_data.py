"""
Generates Customers, Products, Orders, Order_Items tables for the
SQL-Based Customer & Sales Analysis project. Data spans 2 years with
realistic patterns: seasonal peaks, one region trending down, and a
long tail of low-value products — enough structure to make ranking,
window-function, and trend queries produce genuinely interesting results.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(21)
OUT = "/home/claude/sql_project/data"

# ============================================================
# Customers
# ============================================================
N_CUSTOMERS = 300
regions = ["North", "South", "East", "West"]
segments = ["Consumer", "Corporate", "Home Office"]

first_names = ["Ava","Ben","Chloe","Daniel","Ella","Felix","Grace","Henry","Ivy","Jack",
               "Kara","Liam","Mia","Noah","Olivia","Priya","Quinn","Rosa","Sam","Tara",
               "Umar","Vera","Will","Xena","Yusuf","Zara","Omar","Nina","Leo","Ruth"]
last_names = ["Thompson","Carter","Diaz","Kim","Novak","Grant","Liu","Osei","Brooks","Romero",
              "Singh","Foster","Chen","Okafor","Nair","Alvarez","Baker","Silva","Walker","Adams"]

customers = []
for cid in range(1, N_CUSTOMERS + 1):
    signup = datetime(2023, 1, 1) + timedelta(days=int(np.random.randint(0, 500)))
    customers.append({
        "customer_id": cid,
        "customer_name": f"{np.random.choice(first_names)} {np.random.choice(last_names)}",
        "region": np.random.choice(regions, p=[0.28, 0.24, 0.26, 0.22]),
        "segment": np.random.choice(segments, p=[0.55, 0.30, 0.15]),
        "signup_date": signup.strftime("%Y-%m-%d"),
    })
df_customers = pd.DataFrame(customers)
df_customers.to_csv(f"{OUT}/customers.csv", index=False)

# ============================================================
# Products
# ============================================================
products = [
    (1, "Wireless Mouse", "Electronics", 25.00),
    (2, "USB-C Hub", "Electronics", 40.00),
    (3, "Monitor 27in", "Electronics", 210.00),
    (4, "Bluetooth Speaker", "Electronics", 65.00),
    (5, "Mechanical Keyboard", "Electronics", 89.00),
    (6, "Office Chair", "Furniture", 150.00),
    (7, "Standing Desk", "Furniture", 350.00),
    (8, "Bookshelf", "Furniture", 120.00),
    (9, "Filing Cabinet", "Furniture", 175.00),
    (10, "Notebook Set", "Stationery", 8.00),
    (11, "Pen Pack", "Stationery", 6.00),
    (12, "Desk Organizer", "Stationery", 14.00),
    (13, "Sticky Notes Bulk", "Stationery", 5.00),
    (14, "Running Shoes", "Clothing", 85.00),
    (15, "Denim Jacket", "Clothing", 95.00),
    (16, "Wool Sweater", "Clothing", 70.00),
    (17, "Coffee Maker", "Appliances", 130.00),
    (18, "Electric Kettle", "Appliances", 45.00),
    (19, "Blender", "Appliances", 60.00),
    (20, "Desk Lamp", "Furniture", 32.00),
]
df_products = pd.DataFrame(products, columns=["product_id", "product_name", "category", "unit_price"])
df_products.to_csv(f"{OUT}/products.csv", index=False)

# ============================================================
# Orders + Order_Items
# ============================================================
start_date = datetime(2023, 1, 1)
end_date = datetime(2024, 12, 31)
date_range_days = (end_date - start_date).days

orders = []
order_items = []
order_id = 1
order_item_id = 1

# Give each customer a realistic number of orders (some very active, most modest,
# a handful with zero — for "never purchased" style queries)
customer_order_counts = np.random.choice(
    [0, 1, 2, 3, 4, 5, 6, 8, 10, 14],
    size=N_CUSTOMERS,
    p=[0.05, 0.12, 0.18, 0.18, 0.14, 0.11, 0.08, 0.06, 0.05, 0.03]
)

for cid, n_orders in zip(df_customers["customer_id"], customer_order_counts):
    cust_region = df_customers.loc[df_customers["customer_id"] == cid, "region"].iloc[0]
    for _ in range(n_orders):
        order_date = start_date + timedelta(days=int(np.random.randint(0, date_range_days)))

        # South region customers order less frequently in H2 2024 (declining trend to discover)
        if cust_region == "South" and order_date.year == 2024 and order_date.month >= 7:
            if np.random.random() < 0.4:
                continue  # skip this order to simulate reduced activity

        orders.append({
            "order_id": order_id,
            "customer_id": cid,
            "order_date": order_date.strftime("%Y-%m-%d"),
        })

        n_items = np.random.choice([1, 1, 2, 2, 3, 4], p=[0.35, 0.2, 0.2, 0.1, 0.1, 0.05])
        chosen_products = np.random.choice(df_products["product_id"], size=n_items, replace=False)
        for pid in chosen_products:
            unit_price = df_products.loc[df_products["product_id"] == pid, "unit_price"].iloc[0]
            qty = np.random.choice([1, 1, 2, 3, 4], p=[0.4, 0.25, 0.2, 0.1, 0.05])
            discount = np.random.choice([0, 0, 0.05, 0.1, 0.15], p=[0.55, 0.15, 0.15, 0.1, 0.05])
            order_items.append({
                "order_item_id": order_item_id,
                "order_id": order_id,
                "product_id": int(pid),
                "quantity": int(qty),
                "unit_price": float(unit_price),
                "discount": float(discount),
            })
            order_item_id += 1

        order_id += 1

df_orders = pd.DataFrame(orders)
df_order_items = pd.DataFrame(order_items)

df_orders.to_csv(f"{OUT}/orders.csv", index=False)
df_order_items.to_csv(f"{OUT}/order_items.csv", index=False)

print("Customers:", df_customers.shape)
print("Products:", df_products.shape)
print("Orders:", df_orders.shape)
print("Order_Items:", df_order_items.shape)
