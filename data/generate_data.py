"""
Step 1: Dataset Generation
Generates realistic Supply Chain & Inventory Analytics data
mimicking SAP MM (Materials Management) module data
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# ─────────────────────────────────────────────
# 1. VENDORS (Suppliers)
# ─────────────────────────────────────────────
vendors = pd.DataFrame({
    "vendor_id":   ["V001","V002","V003","V004","V005","V006","V007","V008"],
    "vendor_name": ["TechParts Ltd","GlobalSupply Co","QuickStock Inc",
                    "PrimeMaterials","SwiftVendors","EastTrade Corp",
                    "NorthParts Ltd","SouthSupply Co"],
    "country":     ["India","USA","Germany","China","Japan","UK","Canada","Australia"],
    "rating":      [4.5, 3.8, 4.2, 3.5, 4.8, 4.0, 3.9, 4.3],
    "lead_time_days": [7, 14, 10, 20, 5, 12, 8, 15],
    "payment_terms":  ["Net30","Net45","Net30","Net60","Net15","Net30","Net45","Net30"]
})

# ─────────────────────────────────────────────
# 2. PRODUCTS / MATERIALS
# ─────────────────────────────────────────────
products = pd.DataFrame({
    "product_id":   ["P001","P002","P003","P004","P005","P006","P007","P008","P009","P010"],
    "product_name": ["Steel Rods","Copper Wire","Plastic Sheets","Rubber Gaskets",
                     "Aluminum Sheets","Circuit Boards","Glass Panels","Bolt Sets",
                     "Hydraulic Pipes","Electronic Sensors"],
    "category":     ["Raw Material","Raw Material","Raw Material","Component",
                     "Raw Material","Component","Raw Material","Fastener",
                     "Component","Component"],
    "unit":         ["kg","meters","sq_m","units","kg","units","sq_m","box","meters","units"],
    "unit_price":   [85, 120, 45, 12, 95, 340, 75, 8, 180, 450],
    "reorder_point":[500, 300, 200, 1000, 400, 150, 250, 2000, 100, 200],
    "max_stock":    [2000, 1200, 800, 4000, 1600, 600, 1000, 8000, 400, 800]
})

# ─────────────────────────────────────────────
# 3. WAREHOUSES
# ─────────────────────────────────────────────
warehouses = pd.DataFrame({
    "warehouse_id":   ["WH01","WH02","WH03","WH04"],
    "warehouse_name": ["Mumbai Central","Delhi North","Bangalore South","Chennai East"],
    "city":           ["Mumbai","Delhi","Bangalore","Chennai"],
    "capacity":       [10000, 8000, 12000, 6000]
})

# ─────────────────────────────────────────────
# 4. PURCHASE ORDERS (Procurement)
# ─────────────────────────────────────────────
start_date = datetime(2024, 1, 1)
po_records = []
po_id = 1000

for _ in range(300):
    vendor = vendors.sample(1).iloc[0]
    product = products.sample(1).iloc[0]
    warehouse = warehouses.sample(1).iloc[0]
    order_date = start_date + timedelta(days=random.randint(0, 364))
    lead_time = int(vendor["lead_time_days"] + random.randint(-2, 5))
    delivery_date = order_date + timedelta(days=lead_time)
    quantity = random.randint(50, 500)
    unit_price = float(product["unit_price"]) * random.uniform(0.9, 1.1)
    status = random.choices(
        ["Delivered", "Pending", "Cancelled", "In Transit"],
        weights=[65, 15, 10, 10]
    )[0]

    po_records.append({
        "po_id": f"PO{po_id}",
        "vendor_id": vendor["vendor_id"],
        "vendor_name": vendor["vendor_name"],
        "product_id": product["product_id"],
        "product_name": product["product_name"],
        "category": product["category"],
        "warehouse_id": warehouse["warehouse_id"],
        "warehouse_name": warehouse["warehouse_name"],
        "order_date": order_date.strftime("%Y-%m-%d"),
        "delivery_date": delivery_date.strftime("%Y-%m-%d"),
        "quantity": quantity,
        "unit_price": round(unit_price, 2),
        "total_value": round(quantity * unit_price, 2),
        "status": status,
        "lead_time_days": lead_time
    })
    po_id += 1

purchase_orders = pd.DataFrame(po_records)

# ─────────────────────────────────────────────
# 5. INVENTORY LEVELS (Monthly snapshots)
# ─────────────────────────────────────────────
inv_records = []
for month in range(1, 13):
    for _, product in products.iterrows():
        for _, warehouse in warehouses.iterrows():
            stock = random.randint(0, int(product["max_stock"]))
            inv_records.append({
                "snapshot_month": f"2024-{month:02d}",
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "category": product["category"],
                "warehouse_id": warehouse["warehouse_id"],
                "warehouse_name": warehouse["warehouse_name"],
                "stock_level": stock,
                "reorder_point": product["reorder_point"],
                "max_stock": product["max_stock"],
                "below_reorder": 1 if stock < product["reorder_point"] else 0,
                "unit_price": product["unit_price"],
                "stock_value": round(stock * float(product["unit_price"]), 2)
            })

inventory = pd.DataFrame(inv_records)

# ─────────────────────────────────────────────
# Save raw CSVs
# ─────────────────────────────────────────────
vendors.to_csv("data/raw/vendors.csv", index=False)
products.to_csv("data/raw/products.csv", index=False)
warehouses.to_csv("data/raw/warehouses.csv", index=False)
purchase_orders.to_csv("data/raw/purchase_orders.csv", index=False)
inventory.to_csv("data/raw/inventory.csv", index=False)

print("✅ Raw datasets generated successfully!")
print(f"   Vendors:         {len(vendors)} records")
print(f"   Products:        {len(products)} records")
print(f"   Warehouses:      {len(warehouses)} records")
print(f"   Purchase Orders: {len(purchase_orders)} records")
print(f"   Inventory Snaps: {len(inventory)} records")
