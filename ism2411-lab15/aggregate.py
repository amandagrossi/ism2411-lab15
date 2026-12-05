"""
ISM2411 Lab 15 — Aggregate & Chart — Capstone Warm-up
Amanda Grossi Ferreira

This script uses the cleaned sales data from Lab 14 to answer four business
questions with grouped summaries and charts.

Self-Assessment
1. Each chart has a descriptive title and labeled axes, so a reader can identify
   the main comparison quickly. Q4 uses horizontal bars so the longer category
   labels remain readable.

2. South generated $596,255.96, the highest regional revenue. December generated
   $199,684.11, which was 26.5% above the monthly average. The typical order was
   much smaller than the mean: the median was $144.00 versus a mean of $409.20.

3. The most difficult part was interpreting the histogram because a few very
   large orders raise the mean. Comparing the mean and median made it clearer
   why the median is more representative of a typical order in this dataset.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "clean_sales.csv"
CHART_DIR = BASE_DIR / "charts"
CHART_DIR.mkdir(exist_ok=True)


def dollars(value, _position):
    """Format chart axis values as dollars."""
    return f"${value:,.0f}"


df = pd.read_csv(DATA_FILE, parse_dates=["order_date"])
sns.set_theme(style="whitegrid")


# ---------------------------------------------------------------------------
# Q1: Which region generated the most total revenue?
# Seaborn is used here because it produces a polished bar chart with less
# formatting code than a basic matplotlib bar chart.
# ---------------------------------------------------------------------------
region_revenue = (
    df.groupby("region", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
)

plt.figure(figsize=(8, 5))
ax = sns.barplot(
    data=region_revenue,
    x="region",
    y="revenue",
    hue="region",
    palette="Blues_d",
    legend=False,
)
ax.set_title("Total Revenue by Region")
ax.set_xlabel("Region")
ax.set_ylabel("Total Revenue")
ax.yaxis.set_major_formatter(FuncFormatter(dollars))
plt.tight_layout()
plt.savefig(CHART_DIR / "q1_revenue_by_region.png", dpi=150, bbox_inches="tight")
plt.close()

top_region = region_revenue.iloc[0]
print(
    f"Q1: {top_region['region']} generated the most revenue: "
    f"${top_region['revenue']:,.2f}."
)

# Seaborn difference: sns.barplot works directly with column names and applies
# a cleaner default style, so less code is required for a presentation-ready
# chart than with a basic plt.bar chart.


# ---------------------------------------------------------------------------
# Q2: How did total revenue change from month to month?
# A line chart is appropriate because the values follow a chronological order.
# ---------------------------------------------------------------------------
df["month"] = df["order_date"].dt.month
monthly_revenue = (
    df.groupby("month", as_index=False)["revenue"]
    .sum()
    .set_index("month")
    .reindex(range(1, 13), fill_value=0)
    .reset_index()
)

plt.figure(figsize=(9, 5))
plt.plot(
    monthly_revenue["month"],
    monthly_revenue["revenue"],
    marker="o",
    linewidth=2,
    color="#2a6fbb",
)
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Total Revenue")
plt.xticks(range(1, 13))
plt.gca().yaxis.set_major_formatter(FuncFormatter(dollars))
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(CHART_DIR / "q2_monthly_trend.png", dpi=150, bbox_inches="tight")
plt.close()

monthly_average = monthly_revenue["revenue"].mean()
peak_month = monthly_revenue.loc[monthly_revenue["revenue"].idxmax()]
percent_above_average = (peak_month["revenue"] / monthly_average - 1) * 100
print(
    f"Q2: Month {int(peak_month['month'])} generated the most revenue at "
    f"${peak_month['revenue']:,.2f}, {percent_above_average:.1f}% above the "
    "monthly average."
)


# ---------------------------------------------------------------------------
# Q3: What does the distribution of individual order revenue look like?
# A histogram is appropriate because revenue is a continuous numeric variable.
# ---------------------------------------------------------------------------
plt.figure(figsize=(9, 5))
plt.hist(df["revenue"], bins=20, color="#4c956c", edgecolor="white")
plt.title("Distribution of Order Revenue")
plt.xlabel("Revenue per Order Line")
plt.ylabel("Number of Order Lines")
plt.gca().xaxis.set_major_formatter(FuncFormatter(dollars))
plt.tight_layout()
plt.savefig(CHART_DIR / "q3_order_distribution.png", dpi=150, bbox_inches="tight")
plt.close()

mean_order = df["revenue"].mean()
median_order = df["revenue"].median()
print(f"Q3 mean order revenue: ${mean_order:,.2f}")
print(f"Q3 median order revenue: ${median_order:,.2f}")
print(
    "Q3: The distribution is right-skewed because a small number of large "
    "orders pull the mean above the median. The median better represents a "
    "typical order line."
)


# ---------------------------------------------------------------------------
# Q4: Which product category generated the most total revenue?
# A horizontal bar chart makes the category comparison and long labels clear.
# ---------------------------------------------------------------------------
category_revenue = (
    df.groupby("product_category", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=True)
)

plt.figure(figsize=(9, 6))
plt.barh(
    category_revenue["product_category"],
    category_revenue["revenue"],
    color="#f4a261",
)
plt.title("Total Revenue by Product Category")
plt.xlabel("Total Revenue")
plt.ylabel("Product Category")
plt.gca().xaxis.set_major_formatter(FuncFormatter(dollars))
plt.tight_layout()
plt.savefig(CHART_DIR / "q4_custom.png", dpi=150, bbox_inches="tight")
plt.close()

top_category = category_revenue.iloc[-1]
print(
    f"Q4: {top_category['product_category']} generated the most revenue: "
    f"${top_category['revenue']:,.2f}."
)


# ---------------------------------------------------------------------------
# Exercise 6: Multiple aggregations by region.
# ---------------------------------------------------------------------------
region_summary = (
    df.groupby("region")
    .agg(total_revenue=("revenue", "sum"), order_count=("order_id", "count"))
    .reset_index()
)
region_summary["average_order_value"] = (
    region_summary["total_revenue"] / region_summary["order_count"]
)
print("\nMULTIPLE AGGREGATIONS BY REGION")
print(region_summary.to_string(index=False))

most_orders = region_summary.loc[region_summary["order_count"].idxmax()]
highest_average = region_summary.loc[
    region_summary["average_order_value"].idxmax()
]
# South has the most orders (1,439). North has the highest average order value
# at $452.25 per order line.
print(
    f"Most orders: {most_orders['region']} ({int(most_orders['order_count']):,})"
)
print(
    "Highest average order value: "
    f"{highest_average['region']} "
    f"(${highest_average['average_order_value']:,.2f})"
)

print(f"\nCompleted Lab 15. Charts saved in: {CHART_DIR}")
