"""
Builds excel/SQL_Analysis_Results.xlsx — presents the actual output of the
SQL queries in sql/, formatted for business readability. Since these values
come from running SQL (not from Excel formulas), figures are pasted as
computed results rather than live SUMIFS formulas — this workbook is a
presentation layer on top of the SQL analysis, not a recalculating model.
"""
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import LineChart, BarChart, Reference

DATA = "/home/claude/sql_project/data"
OUT = "/home/claude/sql_project/excel/SQL_Analysis_Results.xlsx"

conn = sqlite3.connect(":memory:")
pd.read_csv(f"{DATA}/customers.csv").to_sql("customers", conn, index=False)
pd.read_csv(f"{DATA}/products.csv").to_sql("products", conn, index=False)
pd.read_csv(f"{DATA}/orders.csv").to_sql("orders", conn, index=False)
pd.read_csv(f"{DATA}/order_items.csv").to_sql("order_items", conn, index=False)
conn.commit()

def q(query):
    return pd.read_sql(query, conn)

# ---- Run the same queries as the .sql files (SQLite syntax) ----
kpis = q("""
SELECT
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS total_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value,
    COUNT(DISTINCT o.customer_id) AS active_customers
FROM orders o JOIN order_items oi ON o.order_id = oi.order_id;
""")

monthly = q("""
SELECT strftime('%Y-%m', o.order_date) AS year_month,
       ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
       COUNT(DISTINCT o.order_id) AS order_count
FROM orders o JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY year_month ORDER BY year_month;
""")

region_yoy = q("""
SELECT c.region, strftime('%Y', o.order_date) AS year,
       ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue
FROM customers c JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.region, year ORDER BY c.region, year;
""")
region_pivot = region_yoy.pivot(index="region", columns="year", values="revenue").reset_index()
region_pivot.columns = ["region", "rev_2023", "rev_2024"]
region_pivot["yoy_change_pct"] = ((region_pivot["rev_2024"] - region_pivot["rev_2023"]) / region_pivot["rev_2023"] * 100).round(1)

category_perf = q("""
SELECT p.category,
       ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
       SUM(oi.quantity) AS units_sold
FROM order_items oi JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category ORDER BY revenue DESC;
""")

top_customers = q("""
WITH customer_revenue AS (
    SELECT c.customer_id, c.customer_name, c.region,
           SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue,
           COUNT(DISTINCT o.order_id) AS order_count
    FROM customers c JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.region
)
SELECT customer_id, customer_name, region, ROUND(total_revenue,2) AS total_revenue, order_count,
       RANK() OVER (ORDER BY total_revenue DESC) AS overall_rank
FROM customer_revenue
ORDER BY overall_rank
LIMIT 20;
""")

value_tiers = q("""
WITH customer_revenue AS (
    SELECT c.customer_id, SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS total_revenue
    FROM customers c JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY c.customer_id
),
tiered AS (
    SELECT customer_id, total_revenue,
        CASE WHEN total_revenue >= 1000 THEN 'High Value'
             WHEN total_revenue >= 400  THEN 'Medium Value'
             ELSE 'Low Value' END AS value_tier
    FROM customer_revenue
)
SELECT value_tier, COUNT(*) AS customer_count, ROUND(SUM(total_revenue),2) AS tier_revenue
FROM tiered GROUP BY value_tier ORDER BY tier_revenue DESC;
""")

repeat_rate = q("""
WITH order_counts AS (SELECT customer_id, COUNT(*) AS order_count FROM orders GROUP BY customer_id)
SELECT COUNT(*) AS total_customers_with_orders,
       SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(100.0 * SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS repeat_purchase_rate_pct
FROM order_counts;
""")

# ============================================================
# Build workbook
# ============================================================
FONT_NAME = "Arial"
HEADER_FILL = PatternFill("solid", fgColor="0F3460")
HEADER_FONT = Font(name=FONT_NAME, color="FFFFFF", bold=True, size=10.5)
TITLE_FONT = Font(name=FONT_NAME, bold=True, size=14, color="1A1A2E")
BODY_FONT = Font(name=FONT_NAME, size=10)
NOTE_FONT = Font(name=FONT_NAME, size=9, italic=True, color="555555")
thin = Side(style="thin", color="CCCCCC")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def write_df(ws, df, start_row, title=None):
    r = start_row
    if title:
        ws.cell(row=r, column=1, value=title).font = TITLE_FONT
        r += 2
    header_row = r
    for j, col in enumerate(df.columns, start=1):
        c = ws.cell(row=header_row, column=j, value=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center")
        c.border = BORDER
    for i, row in enumerate(df.itertuples(index=False), start=header_row + 1):
        for j, val in enumerate(row, start=1):
            cell = ws.cell(row=i, column=j, value=val)
            cell.font = BODY_FONT
            cell.border = BORDER
    return header_row, header_row + len(df)

def autosize(ws, ncols, min_width=10, max_width=32):
    for c in range(1, ncols + 1):
        col_letter = get_column_letter(c)
        max_len = 0
        for cell in ws[col_letter]:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, min_width), max_width)

wb = Workbook()

# ---- Sheet 1: Executive Summary (KPIs) ----
ws1 = wb.active
ws1.title = "Executive Summary"
ws1["A1"] = "SQL-Based Customer & Sales Analysis — Executive Summary"
ws1["A1"].font = TITLE_FONT
ws1.merge_cells("A1:D1")

kpi_labels = ["Total Revenue", "Total Orders", "Average Order Value", "Active Customers", "Repeat Purchase Rate"]
kpi_values = [
    f"${kpis['total_revenue'][0]:,.2f}",
    f"{kpis['total_orders'][0]:,}",
    f"${kpis['avg_order_value'][0]:,.2f}",
    f"{kpis['active_customers'][0]:,}",
    f"{repeat_rate['repeat_purchase_rate_pct'][0]}%",
]
r = 3
for label, val in zip(kpi_labels, kpi_values):
    ws1.cell(row=r, column=1, value=label).font = Font(name=FONT_NAME, bold=True, size=11)
    ws1.cell(row=r, column=2, value=val).font = Font(name=FONT_NAME, size=13, color="0F3460", bold=True)
    r += 1

r += 1
ws1.cell(row=r, column=1, value="Key Insights").font = TITLE_FONT
r += 1
with open("/home/claude/sql_project/data/insights.txt") as f:
    for line in f:
        if line.strip():
            ws1.cell(row=r, column=1, value=line.strip()).font = BODY_FONT
            ws1.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical="top")
            ws1.row_dimensions[r].height = 32
            r += 1
ws1.column_dimensions["A"].width = 100
ws1.column_dimensions["B"].width = 18

# ---- Sheet 2: Monthly Revenue Trend (with chart) ----
ws2 = wb.create_sheet("Monthly Trend")
hdr, end = write_df(ws2, monthly, 1, "Monthly Revenue Trend")
autosize(ws2, len(monthly.columns))

chart = LineChart()
chart.title = "Monthly Revenue Trend"
chart.style = 2
chart.y_axis.title = "Revenue ($)"
data_ref = Reference(ws2, min_col=2, min_row=hdr, max_row=end, max_col=2)
cats_ref = Reference(ws2, min_col=1, min_row=hdr + 1, max_row=end)
chart.add_data(data_ref, titles_from_data=True)
chart.set_categories(cats_ref)
chart.width, chart.height = 22, 10
ws2.add_chart(chart, f"E{hdr}")

# ---- Sheet 3: Region YoY ----
ws3 = wb.create_sheet("Region YoY")
region_display = region_pivot.rename(columns={"rev_2023": "Revenue 2023", "rev_2024": "Revenue 2024", "yoy_change_pct": "YoY Change %"})
hdr3, end3 = write_df(ws3, region_display, 1, "Region Revenue: 2023 vs 2024")
autosize(ws3, len(region_display.columns))

bar = BarChart()
bar.type = "col"
bar.title = "Region Revenue: 2023 vs 2024"
bar.y_axis.title = "Revenue ($)"
data_ref = Reference(ws3, min_col=2, max_col=3, min_row=hdr3, max_row=end3)
cats_ref = Reference(ws3, min_col=1, min_row=hdr3 + 1, max_row=end3)
bar.add_data(data_ref, titles_from_data=True)
bar.set_categories(cats_ref)
bar.width, bar.height = 18, 10
ws3.add_chart(bar, f"F{hdr3}")

# ---- Sheet 4: Category Performance ----
ws4 = wb.create_sheet("Category Performance")
write_df(ws4, category_perf, 1, "Revenue & Units Sold by Category")
autosize(ws4, len(category_perf.columns))

# ---- Sheet 5: Top Customers (window function ranking) ----
ws5 = wb.create_sheet("Top Customers")
write_df(ws5, top_customers, 1, "Top 20 Customers by Revenue (window function ranking)")
autosize(ws5, len(top_customers.columns))

# ---- Sheet 6: Customer Value Tiers (CASE) ----
ws6 = wb.create_sheet("Value Tiers")
write_df(ws6, value_tiers, 1, "Customer Value Tiers (CASE-based segmentation)")
autosize(ws6, len(value_tiers.columns))

wb.save(OUT)
print("Workbook saved to", OUT)
