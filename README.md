# Supply Chain & Inventory Analytics
### SAP Data / Analytics Engineer — Capstone Project | 2026

---

## 📌 Project Overview
An end-to-end Supply Chain & Inventory Analytics solution built using Python, DuckDB, and Matplotlib — following SAP data engineering best practices. This project simulates the full data lifecycle from raw data ingestion through ETL, dimensional modeling, and executive-level dashboard reporting.

---

## 🗂️ Project Structure
```
supply_chain_project/
│
├── data/
│   ├── generate_data.py        ← Step 1: Generate raw datasets
│   ├── raw/                    ← Raw CSVs (vendors, products, POs, inventory)
│   └── processed/              ← Cleaned data + DuckDB analytical database
│
├── etl/
│   └── pipeline.py             ← Step 2: ETL pipeline (Extract → Transform → Load)
│
├── sql/
│   └── transformations.sql     ← SAP BW-style KPI queries & analytical views
│
├── dashboard/
│   └── generate_dashboard.py   ← Step 3: 3-page analytics dashboard
│
├── docs/
│   ├── generate_docs.py        ← Step 4: Documentation PDF generator
│   └── capstone_documentation.pdf
│
└── README.md
```

---

## 🔧 Tech Stack

| Tool | Purpose | SAP Equivalent |
|---|---|---|
| Python + Pandas | ETL scripting | SAP Data Services |
| DuckDB | Analytical database | SAP BW/4HANA |
| SQL Views | KPI queries | BEx Queries / CDS Views |
| Matplotlib + Seaborn | Dashboards | SAP Analytics Cloud |

---

## 📊 Dashboards Generated

1. **Executive KPI Overview** — Monthly procurement trends, order status, top vendors, on-time delivery, inventory heatmap
2. **Inventory Deep Dive** — Stock vs reorder point, monthly inventory value, low-stock alerts, utilization by category
3. **Vendor & Procurement Analysis** — Cancellation rates, lead time vs delivery scatter, order trends, top products

---

## ▶️ How to Run

```bash
# 1. Install dependencies
pip install pandas numpy matplotlib seaborn duckdb reportlab pillow

# 2. Generate datasets
python data/generate_data.py

# 3. Run ETL pipeline
python etl/pipeline.py

# 4. Generate dashboards
python dashboard/generate_dashboard.py

# 5. Generate documentation PDF
python docs/generate_docs.py
```

---

## 📈 Key KPIs Tracked
- Total Procurement Value
- On-Time Delivery %
- Average Lead Time (days)
- Vendor Cancellation Rate
- Stock Utilization %
- Low Stock Alerts by Warehouse
- Quarterly Spend by Category

---

*Submitted as part of SAP Data/Analytics Engineer Capstone Project — April 2026*
