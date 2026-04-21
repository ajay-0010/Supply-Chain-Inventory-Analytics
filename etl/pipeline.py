"""
Step 2: ETL Pipeline
Extracts raw data, Transforms it (cleans + enriches),
Loads into DuckDB analytical database — mimicking SAP Data Services ETL
"""

import pandas as pd
import duckdb
import os

os.makedirs("data/processed", exist_ok=True)

print("=" * 55)
print("  SAP-Style ETL Pipeline — Supply Chain Analytics")
print("=" * 55)

# ─────────────────────────────────────────────
# EXTRACT — Load raw CSVs
# ─────────────────────────────────────────────
print("\n[EXTRACT] Loading raw data sources...")
vendors        = pd.read_csv("data/raw/vendors.csv")
products       = pd.read_csv("data/raw/products.csv")
warehouses     = pd.read_csv("data/raw/warehouses.csv")
purchase_orders = pd.read_csv("data/raw/purchase_orders.csv")
inventory      = pd.read_csv("data/raw/inventory.csv")
print(f"  ✔ Loaded {len(purchase_orders)} purchase orders")
print(f"  ✔ Loaded {len(inventory)} inventory snapshots")

# ─────────────────────────────────────────────
# TRANSFORM — Clean & Enrich
# ─────────────────────────────────────────────
print("\n[TRANSFORM] Cleaning and enriching data...")

# -- Purchase Orders --
purchase_orders["order_date"]    = pd.to_datetime(purchase_orders["order_date"])
purchase_orders["delivery_date"] = pd.to_datetime(purchase_orders["delivery_date"])
purchase_orders.dropna(inplace=True)
purchase_orders["order_month"]   = purchase_orders["order_date"].dt.to_period("M").astype(str)
purchase_orders["order_quarter"] = purchase_orders["order_date"].dt.quarter.apply(lambda q: f"Q{q}")
purchase_orders["order_year"]    = purchase_orders["order_date"].dt.year
purchase_orders["is_delivered"]  = (purchase_orders["status"] == "Delivered").astype(int)
purchase_orders["is_cancelled"]  = (purchase_orders["status"] == "Cancelled").astype(int)

# Delivery performance: on-time = delivered within expected lead time
purchase_orders["actual_lead_time"] = (
    purchase_orders["delivery_date"] - purchase_orders["order_date"]
).dt.days
purchase_orders["on_time_delivery"] = (
    purchase_orders["actual_lead_time"] <= purchase_orders["lead_time_days"]
).astype(int)

# -- Inventory --
inventory["stock_utilization_pct"] = (
    inventory["stock_level"] / inventory["max_stock"] * 100
).round(2)

print("  ✔ Parsed dates and extracted time dimensions")
print("  ✔ Calculated delivery performance flags")
print("  ✔ Calculated stock utilization %")

# ─────────────────────────────────────────────
# LOAD — Into DuckDB (SAP BW-style data warehouse)
# ─────────────────────────────────────────────
print("\n[LOAD] Loading into DuckDB analytical database...")

con = duckdb.connect("data/processed/supply_chain.db")

# Drop and recreate tables
for table in ["dim_vendor","dim_product","dim_warehouse","fact_purchase_orders","fact_inventory"]:
    con.execute(f"DROP TABLE IF EXISTS {table}")

con.execute("CREATE TABLE dim_vendor AS SELECT * FROM vendors")
con.execute("CREATE TABLE dim_product AS SELECT * FROM products")
con.execute("CREATE TABLE dim_warehouse AS SELECT * FROM warehouses")
con.execute("CREATE TABLE fact_purchase_orders AS SELECT * FROM purchase_orders")
con.execute("CREATE TABLE fact_inventory AS SELECT * FROM inventory")

print("  ✔ dim_vendor loaded")
print("  ✔ dim_product loaded")
print("  ✔ dim_warehouse loaded")
print("  ✔ fact_purchase_orders loaded")
print("  ✔ fact_inventory loaded")

# ─────────────────────────────────────────────
# ANALYTICAL VIEWS (like SAP BW InfoProviders)
# ─────────────────────────────────────────────
print("\n[VIEWS] Creating analytical views...")

con.execute("""
CREATE OR REPLACE VIEW vw_monthly_procurement AS
SELECT
    order_month,
    order_quarter,
    category,
    COUNT(*) AS total_orders,
    SUM(total_value) AS total_procurement_value,
    AVG(total_value) AS avg_order_value,
    SUM(is_delivered) AS delivered_orders,
    SUM(is_cancelled) AS cancelled_orders,
    ROUND(AVG(actual_lead_time), 1) AS avg_lead_time_days
FROM fact_purchase_orders
GROUP BY 1, 2, 3
ORDER BY 1
""")

con.execute("""
CREATE OR REPLACE VIEW vw_vendor_performance AS
SELECT
    vendor_id,
    vendor_name,
    COUNT(*) AS total_orders,
    SUM(total_value) AS total_spend,
    ROUND(AVG(actual_lead_time), 1) AS avg_lead_time,
    ROUND(AVG(on_time_delivery) * 100, 1) AS on_time_pct,
    SUM(is_cancelled) AS cancelled_orders,
    ROUND(SUM(is_cancelled) * 100.0 / COUNT(*), 1) AS cancellation_rate
FROM fact_purchase_orders
GROUP BY 1, 2
ORDER BY total_spend DESC
""")

con.execute("""
CREATE OR REPLACE VIEW vw_inventory_health AS
SELECT
    snapshot_month,
    product_name,
    category,
    warehouse_name,
    AVG(stock_level) AS avg_stock,
    AVG(stock_utilization_pct) AS avg_utilization_pct,
    SUM(below_reorder) AS months_below_reorder,
    AVG(stock_value) AS avg_stock_value
FROM fact_inventory
GROUP BY 1, 2, 3, 4
ORDER BY 1
""")

print("  ✔ vw_monthly_procurement")
print("  ✔ vw_vendor_performance")
print("  ✔ vw_inventory_health")

# Export processed CSVs for dashboard
con.execute("SELECT * FROM vw_monthly_procurement").df().to_csv("data/processed/monthly_procurement.csv", index=False)
con.execute("SELECT * FROM vw_vendor_performance").df().to_csv("data/processed/vendor_performance.csv", index=False)
con.execute("SELECT * FROM vw_inventory_health").df().to_csv("data/processed/inventory_health.csv", index=False)
purchase_orders.to_csv("data/processed/purchase_orders_clean.csv", index=False)
inventory.to_csv("data/processed/inventory_clean.csv", index=False)

con.close()
print("\n✅ ETL Pipeline completed successfully!")
print("   Database: data/processed/supply_chain.db")
print("   Processed CSVs saved to: data/processed/")
