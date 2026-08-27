# SQL-Based Customer & Sales Analysis

**Tools:** SQL &middot; MySQL &middot; CTEs &middot; Window Functions &middot; Excel

## Project Overview

An analysis of 2 years of customer and sales data (2023–2024) using SQL —
JOINs, CTEs, CASE statements, aggregations, and window functions — to
calculate revenue, average order value, customer rankings, and identify
purchasing trends and underperforming regions. Results are organized and
presented in a supporting Excel workbook.

## Data Model

```mermaid
erDiagram
  CUSTOMERS ||--o{ ORDERS : places
  ORDERS ||--o{ ORDER_ITEMS : contains
  PRODUCTS ||--o{ ORDER_ITEMS : "ordered as"

  CUSTOMERS {
    int customer_id PK
    string customer_name
    string region
    string segment
    date signup_date
  }
  PRODUCTS {
    int product_id PK
    string product_name
    string category
    decimal unit_price
  }
  ORDERS {
    int order_id PK
    int customer_id FK
    date order_date
  }
  ORDER_ITEMS {
    int order_item_id PK
    int order_id FK
    int product_id FK
    int quantity
    decimal unit_price
    decimal discount
  }
```

## Files in this project

| File | Description |
|---|---|
| `data/customers.csv`, `products.csv`, `orders.csv`, `order_items.csv` | Source data (300 customers, 20 products, 1,124 orders, ~1,860 line items) |
| `data/insights.txt` | Plain-text list of the key findings |
| `sql/00_setup_schema_and_data.sql` | Creates all 4 tables and loads the data — **run this first** |
| `sql/01_joins.sql` | Multi-table JOIN queries (order detail, customers/products never ordered) |
| `sql/02_ctes.sql` | CTE-based queries (customer revenue, AOV, CTE feeding a window function) |
| `sql/03_case_statements.sql` | CASE-based customer value tiering and order-size categorization |
| `sql/04_aggregations.sql` | GROUP BY / HAVING: monthly trend, region YoY, category performance |
| `sql/05_window_functions.sql` | RANK, DENSE_RANK, ROW_NUMBER, LAG, running totals |
| `sql/06_business_kpis.sql` | Headline KPIs: total revenue, AOV, active customers, repeat purchase rate |
| `excel/SQL_Analysis_Results.xlsx` | All query results, formatted with charts, presented for business readability |
| `scripts/` | Python scripts used to generate the synthetic dataset and validate every query's logic before finalizing the SQL |

## How to run this analysis

1. Open **MySQL Workbench** (or any MySQL client)
2. Run `sql/00_setup_schema_and_data.sql` first — this creates and populates all 4 tables
3. Run any of `01_joins.sql` through `06_business_kpis.sql` — each file is independent and can be run in any order
4. Compare your output against `excel/SQL_Analysis_Results.xlsx`, which shows the same queries' results already compiled

> Note: all queries were first validated against an equivalent SQLite database
> during development (see `scripts/03_validate_queries.py`) to confirm the
> logic and results before being finalized in MySQL syntax.

## SQL techniques demonstrated

| Technique | Where used | What it solves |
|---|---|---|
| **Multi-table JOIN** | `01_joins.sql` | Combining customer, order, product data into one readable view |
| **LEFT JOIN + IS NULL** | `01_joins.sql` | Finding customers who never ordered / products never sold |
| **CTE (WITH)** | `02_ctes.sql` | Naming a "customer revenue" calculation once, reusing it across filters and joins |
| **CTE + window function** | `02_ctes.sql`, `05_window_functions.sql` | Ranking within a named, reusable result set |
| **CASE** | `03_case_statements.sql` | Business-rule bucketing (customer value tiers, order size categories) |
| **GROUP BY / HAVING** | `04_aggregations.sql` | Monthly trend, region/category revenue, filtering on aggregated totals |
| **RANK() / DENSE_RANK()** | `05_window_functions.sql` | Customer ranking overall and per-region; top-N products per category |
| **Running total (SUM() OVER)** | `05_window_functions.sql` | Cumulative revenue over time |
| **LAG()** | `05_window_functions.sql` | Month-over-month growth % |
| **ROW_NUMBER()** | `05_window_functions.sql` | Picking each customer's most recent order |

## Key Insights

1. **South region revenue declined ~34% year-over-year**, the steepest drop of any region, driven by reduced order frequency in H2 2024 — the clearest area for commercial follow-up.
2. **North (-22%) and West (-21%) also declined**, while **East grew +18%** — the only region trending upward, worth studying for what's working there.
3. **Furniture is the top-revenue category** ($111K, more than double Electronics at $58K), but **Stationery sells the second-highest unit volume** despite low revenue — a bundling opportunity to lift its average order value.
4. **The top 15 customers by revenue** (identified via a `RANK()` window function) each generated over $2,200 in lifetime revenue — a small, high-value group worth a dedicated retention approach.
5. **High Value customers make up about a third of active customers but ~65% of total revenue** — a concentration worth monitoring and prioritizing for retention.
6. **Repeat purchase rate is 83%** — strong overall retention, meaning the regional revenue decline is more about order frequency/value per customer than customers leaving entirely.

## CV Bullet Points (for reference)

- Analysed customer and sales data using SQL to identify revenue trends, customer performance, purchasing patterns and key business KPIs.
- Applied JOINs, CTEs, CASE statements, aggregations and window functions to transform data and calculate revenue, average order value and customer rankings.
- Used Excel to organise and present results, identifying performance trends and opportunities to support data-driven business decisions.
