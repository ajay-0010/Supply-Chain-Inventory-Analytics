-- ============================================================
-- SAP Supply Chain & Inventory Analytics
-- SQL Transformations (mimicking SAP BW/4HANA Queries)
-- ============================================================

-- ──────────────────────────────────────────────────────────
-- KPI 1: Total Procurement Value by Month
-- ──────────────────────────────────────────────────────────
SELECT
    order_month,
    SUM(total_value)       AS total_procurement_value,
    COUNT(*)               AS total_orders,
    AVG(total_value)       AS avg_order_value
FROM fact_purchase_orders
GROUP BY order_month
ORDER BY order_month;

-- ──────────────────────────────────────────────────────────
-- KPI 2: Vendor Performance Scorecard
-- ──────────────────────────────────────────────────────────
SELECT
    vendor_name,
    COUNT(*)                                     AS total_orders,
    SUM(total_value)                             AS total_spend,
    ROUND(AVG(actual_lead_time), 1)              AS avg_lead_time_days,
    ROUND(AVG(on_time_delivery) * 100, 1)        AS on_time_delivery_pct,
    ROUND(SUM(is_cancelled)*100.0/COUNT(*), 1)   AS cancellation_rate_pct
FROM fact_purchase_orders
GROUP BY vendor_name
ORDER BY total_spend DESC;

-- ──────────────────────────────────────────────────────────
-- KPI 3: Inventory Health — Products Below Reorder Point
-- ──────────────────────────────────────────────────────────
SELECT
    product_name,
    category,
    warehouse_name,
    AVG(stock_level)             AS avg_stock_level,
    MAX(reorder_point)           AS reorder_point,
    ROUND(AVG(stock_utilization_pct), 1) AS avg_utilization_pct,
    SUM(below_reorder)           AS months_below_reorder
FROM fact_inventory
GROUP BY product_name, category, warehouse_name
ORDER BY months_below_reorder DESC;

-- ──────────────────────────────────────────────────────────
-- KPI 4: Procurement Spend by Category (Quarterly)
-- ──────────────────────────────────────────────────────────
SELECT
    order_quarter,
    category,
    SUM(total_value)   AS spend,
    COUNT(*)           AS orders
FROM fact_purchase_orders
GROUP BY order_quarter, category
ORDER BY order_quarter, spend DESC;

-- ──────────────────────────────────────────────────────────
-- KPI 5: Top 5 Products by Procurement Value
-- ──────────────────────────────────────────────────────────
SELECT
    product_name,
    category,
    SUM(total_value)       AS total_procurement_value,
    SUM(quantity)          AS total_quantity_ordered,
    COUNT(*)               AS number_of_orders
FROM fact_purchase_orders
WHERE status = 'Delivered'
GROUP BY product_name, category
ORDER BY total_procurement_value DESC
LIMIT 5;

-- ──────────────────────────────────────────────────────────
-- KPI 6: Order Status Distribution
-- ──────────────────────────────────────────────────────────
SELECT
    status,
    COUNT(*)                              AS count,
    ROUND(COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (), 1)         AS percentage
FROM fact_purchase_orders
GROUP BY status
ORDER BY count DESC;

-- ──────────────────────────────────────────────────────────
-- KPI 7: Warehouse Inventory Value Summary
-- ──────────────────────────────────────────────────────────
SELECT
    warehouse_name,
    SUM(stock_value)         AS total_inventory_value,
    AVG(stock_utilization_pct) AS avg_utilization_pct,
    SUM(below_reorder)       AS total_low_stock_alerts
FROM fact_inventory
GROUP BY warehouse_name
ORDER BY total_inventory_value DESC;
