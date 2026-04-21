"""
Step 3: Dashboard — Supply Chain & Inventory Analytics
Full analytics dashboard using Matplotlib & Seaborn
mimicking SAP Analytics Cloud (SAC) reports
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")
os.makedirs("dashboard", exist_ok=True)

# ─── Load processed data ───────────────────────────────────
po   = pd.read_csv("data/processed/purchase_orders_clean.csv", parse_dates=["order_date"])
inv  = pd.read_csv("data/processed/inventory_clean.csv")
vp   = pd.read_csv("data/processed/vendor_performance.csv")
mp   = pd.read_csv("data/processed/monthly_procurement.csv")

# ─── Color Palette ────────────────────────────────────────
SAP_BLUE   = "#0070F2"
SAP_TEAL   = "#00A5A5"
SAP_GREEN  = "#30B06E"
SAP_ORANGE = "#E97000"
SAP_RED    = "#FF4444"
SAP_PURPLE = "#A100C2"
PALETTE    = [SAP_BLUE, SAP_TEAL, SAP_GREEN, SAP_ORANGE, SAP_RED, SAP_PURPLE, "#FFA500", "#888888"]
BG         = "#F5F7FA"
CARD_BG    = "white"

sns.set_theme(style="whitegrid", font="DejaVu Sans")

# ══════════════════════════════════════════════════════════
# DASHBOARD 1 — Executive KPI Overview
# ══════════════════════════════════════════════════════════
fig = plt.figure(figsize=(20, 24))
fig.patch.set_facecolor(BG)
fig.suptitle("Supply Chain & Inventory Analytics Dashboard\nExecutive KPI Overview — FY 2024",
             fontsize=22, fontweight="bold", color="#1A1A2E", y=0.98)

# ── KPI Cards Row ──────────────────────────────────────────
kpi_axes = [fig.add_axes([0.03 + i*0.235, 0.88, 0.20, 0.07]) for i in range(4)]
delivered = po[po["status"] == "Delivered"]
kpis = [
    ("Total Procurement\nValue", f"₹{po['total_value'].sum()/1e6:.1f}M", SAP_BLUE),
    ("Total Orders", f"{len(po):,}", SAP_TEAL),
    ("On-Time Delivery", f"{po['on_time_delivery'].mean()*100:.1f}%", SAP_GREEN),
    ("Avg Lead Time", f"{po['actual_lead_time'].mean():.1f} days", SAP_ORANGE),
]
for ax, (label, value, color) in zip(kpi_axes, kpis):
    ax.set_facecolor(color)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.text(0.5, 0.65, value, ha="center", va="center", fontsize=20,
            fontweight="bold", color="white", transform=ax.transAxes)
    ax.text(0.5, 0.22, label, ha="center", va="center", fontsize=9,
            color="white", transform=ax.transAxes)

# ── Chart 1: Monthly Procurement Trend ────────────────────
ax1 = fig.add_axes([0.05, 0.62, 0.55, 0.22])
ax1.set_facecolor(CARD_BG)
monthly = po.groupby("order_month")["total_value"].sum() / 1000
ax1.fill_between(range(len(monthly)), monthly.values, alpha=0.25, color=SAP_BLUE)
ax1.plot(range(len(monthly)), monthly.values, color=SAP_BLUE, linewidth=2.5, marker="o", markersize=6)
ax1.set_xticks(range(len(monthly)))
ax1.set_xticklabels(monthly.index, rotation=45, fontsize=8)
ax1.set_title("Monthly Procurement Value (₹ Thousands)", fontsize=13, fontweight="bold", pad=10)
ax1.set_ylabel("Value (₹K)", fontsize=10)
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:,.0f}K"))
ax1.grid(axis="y", alpha=0.4)

# ── Chart 2: Order Status Donut ────────────────────────────
ax2 = fig.add_axes([0.65, 0.62, 0.30, 0.22])
ax2.set_facecolor(CARD_BG)
status_counts = po["status"].value_counts()
colors_status = [SAP_GREEN, SAP_ORANGE, SAP_RED, SAP_TEAL]
wedges, texts, autotexts = ax2.pie(
    status_counts.values, labels=status_counts.index,
    autopct="%1.1f%%", colors=colors_status[:len(status_counts)],
    wedgeprops=dict(width=0.55), startangle=90,
    textprops={"fontsize": 9}
)
for at in autotexts: at.set_fontsize(8)
ax2.set_title("Order Status Distribution", fontsize=13, fontweight="bold")

# ── Chart 3: Top 5 Vendors by Spend ────────────────────────
ax3 = fig.add_axes([0.05, 0.35, 0.55, 0.22])
ax3.set_facecolor(CARD_BG)
top_vendors = vp.nlargest(5, "total_spend")
bars = ax3.barh(top_vendors["vendor_name"], top_vendors["total_spend"]/1000,
                color=PALETTE[:5], edgecolor="white", height=0.6)
for bar, val in zip(bars, top_vendors["total_spend"]):
    ax3.text(bar.get_width() + 10, bar.get_y() + bar.get_height()/2,
             f"₹{val/1000:.0f}K", va="center", fontsize=8.5, fontweight="bold")
ax3.set_title("Top 5 Vendors by Procurement Spend", fontsize=13, fontweight="bold", pad=10)
ax3.set_xlabel("Total Spend (₹K)", fontsize=10)
ax3.invert_yaxis()
ax3.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:.0f}K"))
ax3.grid(axis="x", alpha=0.4)

# ── Chart 4: On-Time Delivery by Vendor ───────────────────
ax4 = fig.add_axes([0.65, 0.35, 0.30, 0.22])
ax4.set_facecolor(CARD_BG)
colors_otd = [SAP_GREEN if v >= 70 else SAP_ORANGE if v >= 50 else SAP_RED
              for v in vp["on_time_pct"]]
ax4.bar(range(len(vp)), vp["on_time_pct"], color=colors_otd, edgecolor="white")
ax4.axhline(70, color=SAP_RED, linestyle="--", linewidth=1.5, label="70% Target")
ax4.set_xticks(range(len(vp)))
ax4.set_xticklabels([v.split()[0] for v in vp["vendor_name"]], rotation=45, fontsize=7.5)
ax4.set_title("On-Time Delivery % by Vendor", fontsize=13, fontweight="bold")
ax4.set_ylabel("On-Time %", fontsize=10)
ax4.set_ylim(0, 110)
ax4.legend(fontsize=8)
ax4.grid(axis="y", alpha=0.4)

# ── Chart 5: Spend by Category (Stacked Bar) ──────────────
ax5 = fig.add_axes([0.05, 0.08, 0.55, 0.22])
ax5.set_facecolor(CARD_BG)
cat_spend = po.groupby(["order_quarter","category"])["total_value"].sum().unstack(fill_value=0) / 1000
cat_spend.plot(kind="bar", ax=ax5, color=PALETTE[:len(cat_spend.columns)],
               edgecolor="white", stacked=True)
ax5.set_title("Quarterly Procurement Spend by Category", fontsize=13, fontweight="bold", pad=10)
ax5.set_xlabel("Quarter", fontsize=10)
ax5.set_ylabel("Spend (₹K)", fontsize=10)
ax5.set_xticklabels(cat_spend.index, rotation=0)
ax5.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:.0f}K"))
ax5.legend(title="Category", fontsize=8, title_fontsize=8, loc="upper right")
ax5.grid(axis="y", alpha=0.4)

# ── Chart 6: Inventory Utilization Heatmap ────────────────
ax6 = fig.add_axes([0.65, 0.08, 0.30, 0.22])
ax6.set_facecolor(CARD_BG)
heat_data = inv.groupby(["warehouse_name","category"])["stock_utilization_pct"].mean().unstack(fill_value=0)
sns.heatmap(heat_data, ax=ax6, cmap="YlOrRd", annot=True, fmt=".0f",
            linewidths=0.5, cbar_kws={"label": "Utilization %"}, annot_kws={"size": 7})
ax6.set_title("Avg Stock Utilization %\n(Warehouse × Category)", fontsize=11, fontweight="bold")
ax6.set_xlabel("Category", fontsize=8)
ax6.set_ylabel("Warehouse", fontsize=8)
ax6.tick_params(axis="x", rotation=30, labelsize=7)
ax6.tick_params(axis="y", rotation=0, labelsize=7)

plt.savefig("dashboard/01_executive_overview.png", dpi=150, bbox_inches="tight",
            facecolor=BG, edgecolor="none")
plt.close()
print("✅ Dashboard 1 saved: 01_executive_overview.png")

# ══════════════════════════════════════════════════════════
# DASHBOARD 2 — Inventory Deep Dive
# ══════════════════════════════════════════════════════════
fig2, axes2 = plt.subplots(2, 2, figsize=(18, 14))
fig2.patch.set_facecolor(BG)
fig2.suptitle("Inventory Deep Dive — Stock Health & Analysis\nFY 2024",
              fontsize=20, fontweight="bold", color="#1A1A2E")

# Chart A: Stock Levels by Product (Latest Month)
ax = axes2[0, 0]
ax.set_facecolor(CARD_BG)
latest = inv[inv["snapshot_month"] == inv["snapshot_month"].max()]
prod_stock = latest.groupby("product_name")[["stock_level","reorder_point"]].mean()
x = range(len(prod_stock))
ax.bar(x, prod_stock["stock_level"], label="Stock Level", color=SAP_BLUE, alpha=0.8, width=0.4, align="center")
ax.bar([i+0.4 for i in x], prod_stock["reorder_point"], label="Reorder Point",
       color=SAP_RED, alpha=0.7, width=0.4, align="center")
ax.set_xticks([i+0.2 for i in x])
ax.set_xticklabels(prod_stock.index, rotation=45, ha="right", fontsize=8)
ax.set_title("Current Stock vs Reorder Point (Latest Month)", fontsize=12, fontweight="bold")
ax.set_ylabel("Units", fontsize=10)
ax.legend(fontsize=9)
ax.grid(axis="y", alpha=0.4)

# Chart B: Monthly Stock Value Trend
ax = axes2[0, 1]
ax.set_facecolor(CARD_BG)
monthly_val = inv.groupby("snapshot_month")["stock_value"].sum() / 1e6
ax.fill_between(range(len(monthly_val)), monthly_val.values, alpha=0.3, color=SAP_TEAL)
ax.plot(range(len(monthly_val)), monthly_val.values, color=SAP_TEAL,
        linewidth=2.5, marker="s", markersize=7)
ax.set_xticks(range(len(monthly_val)))
ax.set_xticklabels(monthly_val.index, rotation=45, fontsize=8)
ax.set_title("Monthly Total Inventory Value (₹ Millions)", fontsize=12, fontweight="bold")
ax.set_ylabel("Value (₹M)", fontsize=10)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:.1f}M"))
ax.grid(axis="y", alpha=0.4)

# Chart C: Low Stock Alerts by Warehouse
ax = axes2[1, 0]
ax.set_facecolor(CARD_BG)
alerts = inv.groupby("warehouse_name")["below_reorder"].sum().sort_values(ascending=True)
colors_alert = [SAP_RED if v > 30 else SAP_ORANGE if v > 20 else SAP_GREEN for v in alerts.values]
bars = ax.barh(alerts.index, alerts.values, color=colors_alert, edgecolor="white", height=0.5)
for bar, val in zip(bars, alerts.values):
    ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
            str(val), va="center", fontsize=10, fontweight="bold")
ax.set_title("Low Stock Alerts by Warehouse\n(Times Below Reorder Point)", fontsize=12, fontweight="bold")
ax.set_xlabel("Number of Alerts", fontsize=10)
ax.grid(axis="x", alpha=0.4)
red_p = mpatches.Patch(color=SAP_RED, label=">30 alerts (Critical)")
ora_p = mpatches.Patch(color=SAP_ORANGE, label="20–30 alerts (Warning)")
grn_p = mpatches.Patch(color=SAP_GREEN, label="<20 alerts (Healthy)")
ax.legend(handles=[red_p, ora_p, grn_p], fontsize=8, loc="lower right")

# Chart D: Product Category Stock Distribution (Box Plot)
ax = axes2[1, 1]
ax.set_facecolor(CARD_BG)
categories = inv["category"].unique()
cat_data = [inv[inv["category"] == cat]["stock_utilization_pct"].values for cat in categories]
bp = ax.boxplot(cat_data, patch_artist=True, notch=False,
                medianprops=dict(color="white", linewidth=2))
for patch, color in zip(bp["boxes"], PALETTE[:len(categories)]):
    patch.set_facecolor(color)
    patch.set_alpha(0.8)
ax.set_xticks(range(1, len(categories)+1))
ax.set_xticklabels(categories, rotation=20, ha="right", fontsize=9)
ax.set_title("Stock Utilization % Distribution by Category", fontsize=12, fontweight="bold")
ax.set_ylabel("Utilization %", fontsize=10)
ax.axhline(80, color=SAP_RED, linestyle="--", linewidth=1.5, label="80% Threshold")
ax.legend(fontsize=9)
ax.grid(axis="y", alpha=0.4)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig("dashboard/02_inventory_deep_dive.png", dpi=150, bbox_inches="tight",
            facecolor=BG, edgecolor="none")
plt.close()
print("✅ Dashboard 2 saved: 02_inventory_deep_dive.png")

# ══════════════════════════════════════════════════════════
# DASHBOARD 3 — Vendor & Procurement Analysis
# ══════════════════════════════════════════════════════════
fig3, axes3 = plt.subplots(2, 2, figsize=(18, 14))
fig3.patch.set_facecolor(BG)
fig3.suptitle("Vendor & Procurement Analysis — FY 2024",
              fontsize=20, fontweight="bold", color="#1A1A2E")

# Chart A: Vendor Cancellation Rate
ax = axes3[0, 0]
ax.set_facecolor(CARD_BG)
vp_sorted = vp.sort_values("cancellation_rate", ascending=False)
colors_cr = [SAP_RED if v > 15 else SAP_ORANGE if v > 10 else SAP_GREEN
             for v in vp_sorted["cancellation_rate"]]
ax.bar(range(len(vp_sorted)), vp_sorted["cancellation_rate"], color=colors_cr, edgecolor="white")
ax.axhline(10, color="black", linestyle="--", linewidth=1.5, label="10% Threshold")
ax.set_xticks(range(len(vp_sorted)))
ax.set_xticklabels([v.split()[0] for v in vp_sorted["vendor_name"]], rotation=30, fontsize=9)
ax.set_title("Cancellation Rate by Vendor (%)", fontsize=12, fontweight="bold")
ax.set_ylabel("Cancellation Rate %", fontsize=10)
ax.legend(fontsize=9)
ax.grid(axis="y", alpha=0.4)

# Chart B: Lead Time vs On-Time Delivery Scatter
ax = axes3[0, 1]
ax.set_facecolor(CARD_BG)
scatter = ax.scatter(vp["avg_lead_time"], vp["on_time_pct"],
                     s=vp["total_spend"]/500, c=vp["total_spend"],
                     cmap="coolwarm", alpha=0.85, edgecolors="white", linewidth=1.5)
for _, row in vp.iterrows():
    ax.annotate(row["vendor_name"].split()[0],
                (row["avg_lead_time"], row["on_time_pct"]),
                fontsize=7.5, ha="center", va="bottom",
                xytext=(0, 6), textcoords="offset points")
plt.colorbar(scatter, ax=ax, label="Total Spend (₹)")
ax.axhline(70, color=SAP_RED, linestyle="--", linewidth=1.5, alpha=0.7)
ax.set_title("Lead Time vs On-Time Delivery\n(bubble size = spend)", fontsize=12, fontweight="bold")
ax.set_xlabel("Avg Lead Time (days)", fontsize=10)
ax.set_ylabel("On-Time Delivery %", fontsize=10)
ax.grid(alpha=0.4)

# Chart C: Monthly Orders Trend by Status
ax = axes3[1, 0]
ax.set_facecolor(CARD_BG)
status_monthly = po.groupby(["order_month","status"]).size().unstack(fill_value=0)
for i, col in enumerate(status_monthly.columns):
    ax.plot(range(len(status_monthly)), status_monthly[col],
            label=col, color=PALETTE[i], linewidth=2, marker="o", markersize=5)
ax.set_xticks(range(len(status_monthly)))
ax.set_xticklabels(status_monthly.index, rotation=45, fontsize=8)
ax.set_title("Monthly Order Count by Status", fontsize=12, fontweight="bold")
ax.set_ylabel("Number of Orders", fontsize=10)
ax.legend(fontsize=9)
ax.grid(alpha=0.4)

# Chart D: Top 5 Products Procurement
ax = axes3[1, 1]
ax.set_facecolor(CARD_BG)
top_prod = po[po["status"]=="Delivered"].groupby("product_name")["total_value"].sum().nlargest(5) / 1000
wedges, texts, autotexts = ax.pie(
    top_prod.values, labels=top_prod.index,
    autopct="%1.1f%%", colors=PALETTE[:5],
    startangle=140, textprops={"fontsize": 8},
    wedgeprops=dict(edgecolor="white", linewidth=2)
)
for at in autotexts: at.set_fontsize(8)
ax.set_title("Top 5 Products by Delivered Value", fontsize=12, fontweight="bold")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig("dashboard/03_vendor_procurement.png", dpi=150, bbox_inches="tight",
            facecolor=BG, edgecolor="none")
plt.close()
print("✅ Dashboard 3 saved: 03_vendor_procurement.png")
print("\n🎉 All dashboards generated in /dashboard/ folder!")
