"""Turn the CSVs in results/ into the PNG charts used in the README and report.

No BigQuery needed: run `python analysis/make_charts.py` after run_analysis.py.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, AQUA, GREY, INK = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#191919"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#cccccc", "xtick.color": "#666666", "ytick.color": "#666666",
                     "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=160)
    plt.close(fig)
    print("saved", name)


# 1. Monthly net revenue and gross margin % (two separate panels, never a dual axis)
k = pd.read_csv(RES / "monthly_kpis.csv", parse_dates=["month"])
k = k[k["month"] >= k["month"].max() - pd.DateOffset(months=35)]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.5), sharex=True, height_ratios=[2, 1])
a1.plot(k["month"], k["net_revenue"] / 1000, color=BLUE, lw=2)
a1.set_title("Monthly net revenue ($ thousands), last 36 complete months")
a1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}k"))
a1.grid(axis="y", color="#eeeeee")
last = k.iloc[-1]
a1.annotate(f"${last.net_revenue/1000:,.0f}k", (last.month, last.net_revenue / 1000),
            xytext=(6, 0), textcoords="offset points", va="center", fontsize=9)
a2.plot(k["month"], k["gross_margin_pct"] * 100, color=BLUE, lw=2)
a2.set_title("Gross margin %  (flat: product mix and prices barely change)")
a2.set_ylim(45, 60)
a2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
a2.grid(axis="y", color="#eeeeee")
save(fig, "monthly_revenue_margin.png")

# 2. Funnel by traffic source
f = pd.read_csv(RES / "funnel_by_source.csv")
f = f[f["traffic_source"] != "ALL"].sort_values("pct_purchase")
fig, ax = plt.subplots(figsize=(8, 3.8))
y = np.arange(len(f))
ax.barh(y + 0.2, f["pct_cart"] * 100, height=0.36, color=BLUE, label="reached cart")
ax.barh(y - 0.2, f["pct_purchase"] * 100, height=0.36, color=ORANGE, label="purchased")
for i, (c, p) in enumerate(zip(f["pct_cart"], f["pct_purchase"])):
    ax.annotate(f"{c:.0%}", (c * 100, i + 0.2), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
    ax.annotate(f"{p:.0%}", (p * 100, i - 0.2), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
ax.set_yticks(y, f["traffic_source"])
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set_title("Share of sessions reaching cart and purchase, by traffic source (last 12 months)")
ax.legend(frameon=False, loc="lower right")
save(fig, "funnel_by_source.png")

# 3. Cohort retention heatmap (sequential single hue)
c = pd.read_csv(RES / "cohort_retention.csv", parse_dates=["cohort_month"])
c = c[(c["months_since_first"] >= 1) & (c["months_since_first"] <= 12)]
cohorts = sorted(c["cohort_month"].unique())[-12:]
grid = (c[c["cohort_month"].isin(cohorts)]
        .pivot(index="cohort_month", columns="months_since_first", values="retention_rate")
        .reindex(columns=range(1, 13)))
fig, ax = plt.subplots(figsize=(10, 4.8))
im = ax.imshow(grid.values * 100, cmap="Blues", aspect="auto", vmin=0)
for (i, j), v in np.ndenumerate(grid.values):
    if not np.isnan(v):
        ax.text(j, i, f"{v*100:.1f}", ha="center", va="center", fontsize=7,
                color="white" if v * 100 > np.nanmax(grid.values) * 100 * 0.6 else INK)
ax.set_xticks(range(12), range(1, 13))
ax.set_yticks(range(len(grid)), [d.strftime("%b %Y") for d in pd.to_datetime(grid.index)])
ax.set_xlabel("Months after first order")
ax.set_title("Cohort retention: % of each first-order cohort ordering again in month N")
fig.colorbar(im, ax=ax, format=mtick.PercentFormatter(decimals=0), shrink=0.8)
for s in ax.spines.values():
    s.set_visible(False)
save(fig, "cohort_retention.png")

# 4. Category revenue vs. margin %
cat = pd.read_csv(RES / "category_performance.csv").sort_values("net_revenue")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 6), sharey=True)
a1.barh(cat["category"], cat["net_revenue"] / 1000, color=BLUE, height=0.65)
a1.set_title("Net revenue, last 12 months ($k)")
a1.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}k"))
a2.barh(cat["category"], cat["gross_margin_pct"] * 100, color=BLUE, height=0.65)
a2.axvline(cat["gross_margin"].sum() / cat["net_revenue"].sum() * 100, color=GREY, ls="--", lw=1)
a2.set_title("Gross margin %  (dashed = overall)")
a2.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
save(fig, "category_revenue_margin.png")

# 5. Channel value
ch = pd.read_csv(RES / "channel_performance.csv").sort_values("net_revenue_per_buyer")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
a1.barh(ch["acquisition_channel"], ch["repeat_rate_of_buyers"] * 100, color=BLUE, height=0.6)
a1.set_title("Repeat rate of buyers")
a1.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
a2.barh(ch["acquisition_channel"], ch["net_revenue_per_buyer"], color=BLUE, height=0.6)
a2.set_title("Net revenue per buyer")
a2.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
save(fig, "channel_value.png")

# 6. Time between orders
rt = pd.read_csv(RES / "repeat_timing.csv")
fig, ax = plt.subplots(figsize=(7, 3.4))
share = rt["repeat_orders"] / rt["repeat_orders"].sum() * 100
ax.bar(rt["gap_bucket"], share, color=BLUE, width=0.65)
for i, v in enumerate(share):
    ax.annotate(f"{v:.0f}%", (i, v), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
ax.set(xlabel="Days since the customer's previous order", title="When do repeat orders happen?")
ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
save(fig, "repeat_timing.png")
