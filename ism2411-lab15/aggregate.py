# ISM2411 Lab 15 — Aggregate & Chart — Capstone Warm-up
# Name: Mateo Urrea
# Run from the ism2411-lab15 folder:  python3 aggregate.py
#
# Reads data/clean_sales.csv (the file Lab 14 wrote) and saves four charts
# into charts/. Revenue here is NET revenue: Lab 14 kept the 85 returns as
# negative rows because they really reduce sales.
#
# =============================================================================
# SELF-ASSESSMENT
# =============================================================================
# 1. Ten-second test.
#    Q1 (revenue by region): yes. The bars are sorted, the top bar is the only
#    dark one, and the title says the finding, so "South is #1" reads at once.
#    Q2 (monthly trend): yes. The dashed average line makes it obvious that the
#    year ends strong and starts slow. The title names December as the peak.
#    Q3 (order sizes): mostly. The long right tail is clear, but a reader might
#    not know what "right-skewed" means, so I marked the mean and median with
#    labeled lines; the gap between them is the finding.
#    Q4 (category revenue): yes. Electronics is clearly the longest bar. What a
#    reader can't see is WHY (big tickets vs. many orders), so I put the order
#    count and average order next to each bar instead of making a second chart.
#
# 2. Findings as numbers with context.
#    Q1: The South region drove $575,323 in net revenue, which is 29.0% above
#        the average of the four named regions ($445,924).
#    Q2: December was the peak month at $198,798 in revenue, which is 31.2%
#        above the monthly average of $151,511.
#    Q3: The median order is $143.00 while the mean is $388.99, 172% higher,
#        because a small number of large orders pull the mean up.
#    Q4: Electronics drove $587,680 in net revenue, 32.3% of the year's total,
#        from only 575 orders (12.3% of all orders).
#
# 3. What felt difficult or unclear.
#    - Deciding what "average" means in the comparison sentence: the data has
#      an "Unknown" region (108 orders Lab 14 couldn't place). I left it on
#      the chart so no revenue disappears, but left it out of the "average
#      region" number because it is not a real region a manager can act on.
#    - Getting all 12 months to show on the x-axis took set_xticks; matplotlib
#      only labels some of them by default.
#    - The returns (negative revenue) show up in the histogram as a small bar
#      left of zero. I need to say in the capstone that totals are net of
#      returns so nobody thinks they are gross sales.
# =============================================================================

import pandas as pd
import matplotlib

matplotlib.use("Agg")  # save PNGs without opening windows
import matplotlib.pyplot as plt
import seaborn as sns

# One accent color for "the answer", one muted color for everything else,
# and quiet gray for axes and gridlines, used the same way in every chart.
ACCENT = "#1f5fbf"
MUTED = "#9db7dd"
INK = "#333333"
GRID = "#e3e3e3"

plt.rcParams.update({
    "figure.dpi": 120,
    "axes.edgecolor": "#b0b0b0",
    "axes.labelcolor": INK,
    "axes.titleweight": "bold",
    "axes.titlesize": 13,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "text.parse_math": False,  # so two "$" in one label are not read as math
})


def dollars(x):
    sign = "-" if x < 0 else ""
    return f"{sign}${abs(x):,.0f}"


def dollar_axis(axis):
    axis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: dollars(v)))


# -----------------------------------------------------------------------------
# Load
# -----------------------------------------------------------------------------
df = pd.read_csv("data/clean_sales.csv")
df["order_date"] = pd.to_datetime(df["order_date"])
print(f"Loaded {len(df):,} orders from {df['order_date'].min():%Y-%m-%d} "
      f"to {df['order_date'].max():%Y-%m-%d}\n")


# =============================================================================
# Q1: Revenue by region
# Business question: Which region brings in the most revenue, so we know where
# to focus sales staff and inventory?
# =============================================================================
by_region = (
    df.groupby("region")["revenue"].sum()
    .reset_index()
    .sort_values("revenue", ascending=False)
)
print("Q1 — Revenue by region")
print(by_region.to_string(index=False), "\n")

top_region = by_region.iloc[0]
named = by_region[by_region["region"] != "Unknown"]
region_avg = named["revenue"].mean()
pct_above = (top_region["revenue"] / region_avg - 1) * 100

fig, ax = plt.subplots(figsize=(8, 5))
colors = [ACCENT if i == 0 else MUTED for i in range(len(by_region))]
bars = ax.bar(by_region["region"], by_region["revenue"], color=colors, width=0.6)
ax.bar_label(bars, labels=[dollars(v) for v in by_region["revenue"]],
             padding=3, fontsize=9, color=INK)
ax.set_title(f"{top_region['region']} leads all regions in 2025 net revenue")
ax.set_xlabel("Region")
ax.set_ylabel("Total net revenue (USD)")
dollar_axis(ax.yaxis)
ax.grid(axis="y", color=GRID)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("charts/q1_revenue_by_region.png")
plt.close(fig)

# The South region is the top region with $575,323 in net revenue, 29.0% above
# the average of the four named regions.
print(f"Finding: The {top_region['region']} region is the top region with "
      f"{dollars(top_region['revenue'])} in net revenue, {pct_above:.1f}% above "
      f"the average of the four named regions ({dollars(region_avg)}).\n")


# =============================================================================
# Q2: Monthly revenue trend
# Business question: How does revenue move through the year, and which month
# is the peak we should staff and stock for?
# =============================================================================
df["month"] = df["order_date"].dt.month
by_month = df.groupby("month")["revenue"].sum().reset_index()
print("Q2 — Revenue by month")
print(by_month.to_string(index=False), "\n")

month_avg = by_month["revenue"].mean()
peak = by_month.loc[by_month["revenue"].idxmax()]
peak_pct = (peak["revenue"] / month_avg - 1) * 100
full_names = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
peak_name = full_names[int(peak["month"]) - 1]

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(by_month["month"], by_month["revenue"], color=ACCENT, linewidth=2,
        marker="o", markersize=7)
ax.axhline(month_avg, color="#888888", linestyle="--", linewidth=1)
ax.text(1.0, month_avg - 1500, f"Monthly average {dollars(month_avg)}",
        ha="left", va="top", fontsize=9, color="#666666")
ax.annotate(f"Peak: {peak_name} {dollars(peak['revenue'])}\n(+{peak_pct:.1f}% vs. avg)",
            xy=(peak["month"], peak["revenue"]), xytext=(-175, -45),
            textcoords="offset points", fontsize=9, color=INK,
            arrowprops=dict(arrowstyle="-", color="#888888"))
ax.set_xticks(range(1, 13))
ax.set_xticklabels(month_names)
ax.set_title(f"Revenue builds through 2025 and peaks in {peak_name}")
ax.set_xlabel("Month (2025)")
ax.set_ylabel("Total net revenue (USD)")
dollar_axis(ax.yaxis)
ax.grid(axis="y", color=GRID)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("charts/q2_monthly_trend.png")
plt.close(fig)

# December is the peak month at $198,798, 31.2% above the monthly average
# of $151,511.
print(f"Finding: {peak_name} is the peak month at {dollars(peak['revenue'])}, "
      f"{peak_pct:.1f}% above the monthly average of {dollars(month_avg)}.\n")


# =============================================================================
# Q3: Order size distribution   (Seaborn version — Exercise 5)
# Business question: What does a typical order look like, and should we report
# the mean or the median order size?
# =============================================================================
median_order = df["revenue"].median()
mean_order = df["revenue"].mean()
print("Q3 — Order size")
print(f"Median order size: ${median_order:,.2f}")
print(f"Mean order size:   ${mean_order:,.2f}\n")

# Matplotlib version I started with (replaced by Seaborn below):
#   fig, ax = plt.subplots(figsize=(9, 5))
#   ax.hist(df["revenue"], bins=20, color=ACCENT, edgecolor="white")
#
# EXERCISE 5 — Seaborn difference I observed:
#   sns.histplot is the same one line as plt.hist, but it gives more
#   information for free: kde=True draws a smooth density curve over the
#   bars, which shows the long right tail more clearly than the bars alone.
#   Getting that curve in plain matplotlib would take several extra lines
#   (computing the density myself). Seaborn also labels the y-axis "Count"
#   on its own and takes the column name instead of a Series.
fig, ax = plt.subplots(figsize=(9, 5))
sns.histplot(data=df, x="revenue", bins=20, kde=True, color=ACCENT,
             edgecolor="white", ax=ax)
ax.axvline(median_order, color=INK, linestyle="-", linewidth=1.5,
           label=f"Median ${median_order:,.0f}")
ax.axvline(mean_order, color=INK, linestyle="--", linewidth=1.5,
           label=f"Mean ${mean_order:,.0f}")
ax.legend(frameon=False)
ax.set_title("Most orders are small; a few large orders stretch the right tail")
ax.set_xlabel("Order revenue (USD, negative = return)")
ax.set_ylabel("Number of orders")
dollar_axis(ax.xaxis)
ax.grid(axis="y", color=GRID)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("charts/q3_order_distribution.png")
plt.close(fig)

# The distribution is right-skewed: most orders are small and a few very large
# orders pull the mean ($388.99) far above the median ($143.00), so an analyst
# should report the median as the "typical" order and use the mean only when
# total revenue (orders x mean) is what matters.
print("Finding: The distribution is right-skewed (mean far above median), so "
      "the median is the better measure of a typical order.\n")


# =============================================================================
# Q4: My own question — which product categories make the money?
# Business question: Which product categories drive revenue, and is it because
# they sell many orders or because each order is large? A manager deciding
# what to promote or stock more of needs both answers.
#
# Chart type: horizontal bar chart, sorted largest to smallest. It compares
# one number across 8 categories with no time order, and horizontal bars keep
# long names like "Office Supplies" readable without tilting them. I label each
# bar with its order count and average order instead of a second y-axis, so the
# "many orders vs. big orders" story is visible without a confusing chart.
# =============================================================================
by_cat = (
    df.groupby("product_category")["revenue"]
    .agg(total="sum", orders="count", avg_order="mean")
    .reset_index()
    .sort_values("total", ascending=True)  # ascending so biggest is on top
)
print("Q4 — Revenue by product category")
print(by_cat.sort_values("total", ascending=False).to_string(index=False), "\n")

top_cat = by_cat.iloc[-1]
cat_share = top_cat["total"] / df["revenue"].sum() * 100
order_share = top_cat["orders"] / len(df) * 100

fig, ax = plt.subplots(figsize=(9, 5.5))
colors = [ACCENT if c == top_cat["product_category"] else MUTED
          for c in by_cat["product_category"]]
bars = ax.barh(by_cat["product_category"], by_cat["total"], color=colors, height=0.6)
ax.bar_label(bars,
             labels=[f"{dollars(t)}  ·  {o:,} orders, avg {dollars(a)}"
                     for t, o, a in zip(by_cat["total"], by_cat["orders"], by_cat["avg_order"])],
             padding=4, fontsize=8.5, color=INK)
ax.set_xlim(0, by_cat["total"].max() * 1.55)
ax.set_title("Electronics earns the most from big-ticket orders, not volume")
ax.set_xlabel("Total net revenue (USD)")
ax.set_ylabel("Product category")
dollar_axis(ax.xaxis)
ax.grid(axis="x", color=GRID)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("charts/q4_custom.png")
plt.close(fig)

# Electronics brings in $587,680 (32.3% of all net revenue) from just 575
# orders (12.3% of orders), because its average order is about $1,022.
# Office Supplies has the MOST orders (909) but averages only $136 each.
print(f"Finding: {top_cat['product_category']} brings in {dollars(top_cat['total'])} "
      f"({cat_share:.1f}% of net revenue) from only {top_cat['orders']:,} orders "
      f"({order_share:.1f}% of orders), averaging {dollars(top_cat['avg_order'])} per order.\n")


# =============================================================================
# Exercise 6: Multiple aggregations in one .agg() call
# Business question: Does the top region win on number of orders, on order
# size, or both?
# =============================================================================
region_stats = (
    df.groupby("region")
    .agg(total_revenue=("revenue", "sum"), order_count=("revenue", "count"))
    .reset_index()
)
region_stats["avg_order_value"] = (
    region_stats["total_revenue"] / region_stats["order_count"]
).round(2)
region_stats = region_stats.sort_values("total_revenue", ascending=False)
print("Exercise 6 — Revenue and order count per region")
print(region_stats.to_string(index=False), "\n")

# ANSWER:
# - Most orders: South, with 1,457 orders. That volume is why it leads in
#   total revenue.
# - Highest average order value: North, at $423.03 per order
#   ($439,951 / 1,040 orders), even though it is third in total revenue.
#   So South wins on volume, North wins on order size.
most_orders = region_stats.loc[region_stats["order_count"].idxmax()]
best_aov = region_stats.loc[region_stats["avg_order_value"].idxmax()]
print(f"Most orders: {most_orders['region']} ({most_orders['order_count']:,})")
print(f"Highest average order value: {best_aov['region']} "
      f"(${best_aov['avg_order_value']:,.2f})")

print("\nSaved 4 charts to charts/")
