"""
Step 4: Project Documentation Generator
Creates a professional 5-page PDF documentation
as per Capstone submission guidelines
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, HRFlowable, PageBreak)
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import os

# Colors
SAP_BLUE   = HexColor("#0070F2")
SAP_DARK   = HexColor("#1A1A2E")
SAP_LIGHT  = HexColor("#E8F4FD")
SAP_TEAL   = HexColor("#00A5A5")
GREY       = HexColor("#666666")
LIGHT_GREY = HexColor("#F5F7FA")
WHITE      = colors.white

PAGE_W, PAGE_H = A4

# ── Page numbering ─────────────────────────────────────────
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for i, state in enumerate(self._saved_page_states):
            self.__dict__.update(state)
            self._draw_page_number(i + 1, num_pages)
            super().showPage()
        super().save()

    def _draw_page_number(self, page_num, page_count):
        self.setFont("Helvetica", 9)
        self.setFillColor(GREY)
        self.drawRightString(PAGE_W - 2*cm, 1.2*cm, f"Page {page_num} of {page_count}")
        self.setStrokeColor(SAP_BLUE)
        self.setLineWidth(0.5)
        self.line(2*cm, 1.6*cm, PAGE_W - 2*cm, 1.6*cm)

# ── Styles ─────────────────────────────────────────────────
styles = getSampleStyleSheet()

def make_style(name, font="Helvetica", size=12, color=SAP_DARK,
               align=TA_JUSTIFY, bold=False, space_before=6, space_after=6):
    return ParagraphStyle(
        name, fontName=f"Helvetica-Bold" if bold else font,
        fontSize=size, textColor=color, alignment=align,
        spaceAfter=space_after, spaceBefore=space_before,
        leading=size * 1.5
    )

H1    = make_style("H1",  size=15, color=SAP_BLUE, bold=True, align=TA_LEFT, space_before=14, space_after=8)
H2    = make_style("H2",  size=14, color=SAP_DARK, bold=True, align=TA_LEFT, space_before=10, space_after=6)
BODY  = make_style("Body",size=12, color=SAP_DARK, align=TA_JUSTIFY)
SMALL = make_style("Small",size=10, color=GREY, align=TA_LEFT)
CENTER= make_style("Center", size=12, color=SAP_DARK, align=TA_CENTER)
TITLE_BIG = make_style("TitleBig", size=22, color=WHITE, bold=True, align=TA_CENTER)
SUBTITLE  = make_style("Subtitle", size=13, color=HexColor("#CCE8FF"), align=TA_CENTER)

def hr(): return HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8, spaceBefore=8)
def sp(h=0.3): return Spacer(1, h*cm)

# ── Build PDF ──────────────────────────────────────────────
doc = SimpleDocTemplate(
    "docs/capstone_documentation.pdf",
    pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm,
    topMargin=2.5*cm, bottomMargin=2.5*cm
)

os.makedirs("docs", exist_ok=True)
story = []

# ══════════════════════════════════════════════════════════
# PAGE 1 — TITLE PAGE
# ══════════════════════════════════════════════════════════
# Blue header banner
header_data = [[Paragraph("Supply Chain &amp; Inventory Analytics", TITLE_BIG)],
               [Paragraph("An SAP-Aligned Data Engineering Capstone Project", SUBTITLE)]]
header_table = Table(header_data, colWidths=[PAGE_W - 4*cm])
header_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), SAP_BLUE),
    ("TOPPADDING",    (0,0), (-1,-1), 30),
    ("BOTTOMPADDING", (0,0), (-1,-1), 30),
    ("LEFTPADDING",   (0,0), (-1,-1), 20),
    ("RIGHTPADDING",  (0,0), (-1,-1), 20),
    ("ROUNDEDCORNERS", [10]),
]))
story.append(header_table)
story.append(sp(1.0))

# Decorative teal line
story.append(HRFlowable(width="60%", thickness=3, color=SAP_TEAL,
                         spaceAfter=20, spaceBefore=0, hAlign="CENTER"))

# Student info table
info_data = [
    ["Name",         "_____________ [Your Name Here] _____________"],
    ["Roll Number",  "_____________ [Your Roll No.] ______________"],
    ["Batch/Program","SAP Data / Analytics Engineer"],
    ["Submission Date","April 21, 2026"],
    ["Tools Used",   "Python · DuckDB · Matplotlib · Seaborn"],
]
info_table = Table(info_data, colWidths=[5*cm, 10*cm])
info_table.setStyle(TableStyle([
    ("FONTNAME",    (0,0), (0,-1), "Helvetica-Bold"),
    ("FONTNAME",    (1,0), (1,-1), "Helvetica"),
    ("FONTSIZE",    (0,0), (-1,-1), 12),
    ("TEXTCOLOR",   (0,0), (0,-1), SAP_BLUE),
    ("TEXTCOLOR",   (1,0), (1,-1), SAP_DARK),
    ("ROWBACKGROUNDS",(0,0),(-1,-1),[LIGHT_GREY, WHITE]),
    ("TOPPADDING",  (0,0),(-1,-1), 10),
    ("BOTTOMPADDING",(0,0),(-1,-1), 10),
    ("LEFTPADDING", (0,0),(-1,-1), 12),
    ("GRID",        (0,0),(-1,-1), 0.3, HexColor("#CCCCCC")),
]))
story.append(info_table)
story.append(sp(1.0))

story.append(HRFlowable(width="60%", thickness=3, color=SAP_TEAL,
                         spaceAfter=10, hAlign="CENTER"))
story.append(Paragraph("Capstone Project Submission | 2026", CENTER))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════
# PAGE 2 — PROBLEM STATEMENT & SOLUTION
# ══════════════════════════════════════════════════════════
story.append(Paragraph("1. Problem Statement", H1))
story.append(hr())
story.append(Paragraph(
    "Modern supply chains generate massive volumes of transactional data across procurement, "
    "inventory, and vendor management. Organizations struggle to gain real-time visibility into "
    "stock health, vendor performance, and procurement efficiency. Without a consolidated analytics "
    "layer, decision-makers cannot identify critical issues such as stockouts, underperforming vendors, "
    "or budget overruns before they impact operations.", BODY))
story.append(sp())
story.append(Paragraph(
    "In SAP environments, this data is typically stored across MM (Materials Management) and WM "
    "(Warehouse Management) modules. However, extracting actionable insights requires a dedicated "
    "analytical pipeline — the core responsibility of an SAP Data &amp; Analytics Engineer.", BODY))

story.append(sp(0.8))
story.append(Paragraph("2. Solution Overview", H1))
story.append(hr())
story.append(Paragraph(
    "This project implements a complete, end-to-end Supply Chain &amp; Inventory Analytics solution "
    "following SAP data engineering best practices. The solution covers the full data lifecycle — from "
    "raw data ingestion through transformation, modeling, and visualization — closely mirroring what "
    "an SAP BW/4HANA and SAP Analytics Cloud implementation would deliver.", BODY))

story.append(sp(0.5))
story.append(Paragraph("Architecture Flow", H2))

arch_data = [
    ["Stage", "Tool Used", "SAP Equivalent", "Output"],
    ["Data Sources", "Python (Faker/NumPy)", "SAP ECC / S/4HANA", "Raw CSVs"],
    ["ETL Pipeline", "Python + Pandas", "SAP Data Services", "Cleaned Data"],
    ["Data Warehouse", "DuckDB", "SAP BW/4HANA", "Star Schema DB"],
    ["Transformations", "SQL Views", "BW Transformations", "KPI Tables"],
    ["Visualization", "Matplotlib + Seaborn", "SAP Analytics Cloud", "Dashboards"],
]
arch_table = Table(arch_data, colWidths=[3.5*cm, 4*cm, 4*cm, 3.5*cm])
arch_table.setStyle(TableStyle([
    ("BACKGROUND",  (0,0), (-1,0), SAP_BLUE),
    ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
    ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",    (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[LIGHT_GREY, WHITE]),
    ("GRID",        (0,0), (-1,-1), 0.3, HexColor("#CCCCCC")),
    ("TOPPADDING",  (0,0),(-1,-1), 7),
    ("BOTTOMPADDING",(0,0),(-1,-1), 7),
    ("LEFTPADDING", (0,0),(-1,-1), 8),
    ("ALIGN",       (0,0), (-1,-1), "CENTER"),
    ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
]))
story.append(arch_table)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════
# PAGE 3 — FEATURES & SCREENSHOTS
# ══════════════════════════════════════════════════════════
story.append(Paragraph("3. Key Features", H1))
story.append(hr())

features = [
    ("📦 Realistic Dataset Generation",
     "Simulated 300 purchase orders, 480 inventory snapshots across 10 products, "
     "8 vendors, and 4 warehouses — mirroring real SAP MM transactional data."),
    ("⚙️ ETL Pipeline",
     "A structured Extract-Transform-Load pipeline cleans raw data, parses dates, "
     "computes KPIs (lead time, on-time delivery, stock utilization), and loads into a "
     "DuckDB analytical database with a star schema (fact + dimension tables)."),
    ("🗄️ SQL Analytical Layer",
     "Seven analytical SQL queries and three reusable views (vw_monthly_procurement, "
     "vw_vendor_performance, vw_inventory_health) mimic SAP BW InfoProviders and BEx queries."),
    ("📊 3-Page Analytics Dashboard",
     "Three dashboards: Executive KPI Overview, Inventory Deep Dive, and Vendor Analysis — "
     "with 12 chart types including trend lines, heatmaps, scatter plots, and donut charts."),
    ("🔔 Low Stock Alert Logic",
     "Automated flagging of inventory records falling below reorder point, enabling "
     "proactive replenishment decisions — equivalent to SAP MM MRP (Material Requirements Planning)."),
]
for title, desc in features:
    row = Table([[Paragraph(f"<b>{title}</b>", make_style("FT", size=11, color=SAP_BLUE, bold=True)),
                  Paragraph(desc, make_style("FD", size=11, color=SAP_DARK))]],
                colWidths=[5*cm, 10*cm])
    row.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(-1,-1), LIGHT_GREY),
        ("TOPPADDING", (0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
        ("LEFTPADDING", (0,0),(-1,-1), 10),
        ("VALIGN",     (0,0),(-1,-1), "TOP"),
        ("ROUNDEDCORNERS", [5]),
    ]))
    story.append(row)
    story.append(sp(0.2))

story.append(sp(0.5))
story.append(Paragraph("4. Dashboard Screenshots", H1))
story.append(hr())
story.append(Paragraph(
    "Below is the Executive KPI Overview dashboard showing monthly procurement trends, "
    "order status distribution, top vendor spend, on-time delivery rates, and inventory heatmap.", BODY))
story.append(sp(0.3))

# Insert dashboard screenshot
if os.path.exists("dashboard/01_executive_overview.png"):
    img = Image("dashboard/01_executive_overview.png", width=16*cm, height=11*cm)
    story.append(img)

story.append(PageBreak())

# ══════════════════════════════════════════════════════════
# PAGE 4 — MORE SCREENSHOTS + TECH STACK
# ══════════════════════════════════════════════════════════
story.append(Paragraph("Dashboard 2 — Inventory Deep Dive", H2))
story.append(Paragraph(
    "Stock vs reorder point analysis, monthly inventory value trend, warehouse low-stock "
    "alerts, and stock utilization distribution by product category.", BODY))
story.append(sp(0.3))
if os.path.exists("dashboard/02_inventory_deep_dive.png"):
    img2 = Image("dashboard/02_inventory_deep_dive.png", width=16*cm, height=10*cm)
    story.append(img2)

story.append(sp(0.5))
story.append(Paragraph("5. Tech Stack", H1))
story.append(hr())

tech_data = [
    ["Technology", "Version", "Purpose", "SAP Equivalent"],
    ["Python",      "3.11+",  "ETL scripting, data generation", "SAP Data Services"],
    ["Pandas",      "2.x",    "Data wrangling & transformation", "SAP HANA DataFrames"],
    ["DuckDB",      "0.10+",  "Embedded analytical database",   "SAP BW/4HANA"],
    ["SQL",         "Standard","KPI queries & analytical views", "BEx Queries / CDS Views"],
    ["Matplotlib",  "3.8+",   "Chart generation",               "SAP Analytics Cloud"],
    ["Seaborn",     "0.13+",  "Statistical visualizations",     "SAP Analytics Cloud"],
    ["CSV/JSON",    "—",      "Data exchange format",           "SAP IDocs / Flat Files"],
]
tech_table = Table(tech_data, colWidths=[3.5*cm, 2.5*cm, 5*cm, 4*cm])
tech_table.setStyle(TableStyle([
    ("BACKGROUND",  (0,0), (-1,0), SAP_TEAL),
    ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
    ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",    (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[LIGHT_GREY, WHITE]),
    ("GRID",        (0,0), (-1,-1), 0.3, HexColor("#CCCCCC")),
    ("TOPPADDING",  (0,0),(-1,-1), 7),
    ("BOTTOMPADDING",(0,0),(-1,-1), 7),
    ("LEFTPADDING", (0,0),(-1,-1), 8),
    ("ALIGN",       (0,0), (-1,-1), "CENTER"),
    ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
]))
story.append(tech_table)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════
# PAGE 5 — UNIQUE POINTS & FUTURE IMPROVEMENTS
# ══════════════════════════════════════════════════════════
story.append(Paragraph("Dashboard 3 — Vendor &amp; Procurement Analysis", H2))
if os.path.exists("dashboard/03_vendor_procurement.png"):
    img3 = Image("dashboard/03_vendor_procurement.png", width=16*cm, height=10*cm)
    story.append(img3)

story.append(sp(0.5))
story.append(Paragraph("6. Unique Points", H1))
story.append(hr())

unique = [
    "SAP Module Mapping: Every tool and concept is explicitly mapped to its SAP counterpart "
    "(SAP BW, Data Services, Analytics Cloud), demonstrating domain understanding beyond just coding.",
    "Star Schema Design: The database follows a proper dimensional model with fact and dimension "
    "tables — exactly as implemented in SAP BW/4HANA InfoProviders.",
    "Automated KPI Computation: On-time delivery %, stock utilization %, and low-stock alerts are "
    "computed programmatically within the ETL layer — not as manual calculations.",
    "Three-Level Dashboard: Dashboards cover Executive, Operational, and Analytical views — "
    "matching the multi-tier reporting approach used in SAP Analytics Cloud.",
    "Reusable SQL Views: Analytical views are designed to be reusable across reporting layers, "
    "mirroring the CDS (Core Data Services) view approach in SAP S/4HANA.",
]
for i, point in enumerate(unique, 1):
    story.append(Paragraph(f"<b>{i}.</b> {point}", BODY))
    story.append(sp(0.2))

story.append(sp(0.6))
story.append(Paragraph("7. Future Improvements", H1))
story.append(hr())

future = [
    ("Real SAP BW/4HANA Integration",
     "Connect to actual SAP BW extractors using SAP's ODP (Operational Data Provisioning) framework."),
    ("SAP Analytics Cloud Migration",
     "Port dashboards to SAP Analytics Cloud (SAC) for enterprise-grade, real-time reporting."),
    ("Machine Learning Forecasting",
     "Add demand forecasting using scikit-learn or Prophet to predict future stock requirements."),
    ("Apache Kafka Streaming",
     "Implement real-time inventory updates via event-driven architecture with Kafka."),
    ("REST API Layer",
     "Expose KPIs as REST APIs using FastAPI, enabling integration with SAP Fiori dashboards."),
]
fi_data = [["Improvement", "Description"]] + [[f, d] for f, d in future]
fi_table = Table(fi_data, colWidths=[6*cm, 9*cm])
fi_table.setStyle(TableStyle([
    ("BACKGROUND",  (0,0), (-1,0), SAP_DARK),
    ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
    ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME",    (0,1), (0,-1), "Helvetica-Bold"),
    ("FONTSIZE",    (0,0), (-1,-1), 10),
    ("TEXTCOLOR",   (0,1), (0,-1), SAP_BLUE),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[LIGHT_GREY, WHITE]),
    ("GRID",        (0,0), (-1,-1), 0.3, HexColor("#CCCCCC")),
    ("TOPPADDING",  (0,0),(-1,-1), 8),
    ("BOTTOMPADDING",(0,0),(-1,-1), 8),
    ("LEFTPADDING", (0,0),(-1,-1), 10),
    ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
]))
story.append(fi_table)

story.append(sp(0.8))
story.append(HRFlowable(width="100%", thickness=2, color=SAP_BLUE, spaceAfter=10))
story.append(Paragraph(
    "This project demonstrates a complete, industry-aligned SAP Data &amp; Analytics Engineering "
    "workflow — from raw data ingestion to executive-level reporting — without requiring direct "
    "SAP portal access, while maintaining full alignment with SAP's architectural principles.",
    make_style("Final", size=11, color=GREY, align=TA_CENTER)
))

# ── Build ──────────────────────────────────────────────────
doc.build(story, canvasmaker=NumberedCanvas)
print("✅ Documentation PDF created: docs/capstone_documentation.pdf")
