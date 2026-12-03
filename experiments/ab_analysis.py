"""A/B test analysis: Kevin Hillstrom's MineThatData E-Mail Analytics Challenge (2008).

A real randomized experiment run by an online retailer: 64,000 recent customers
were split at random into three groups for two weeks:
    "Mens E-Mail"   - sent an email featuring men's merchandise
    "Womens E-Mail" - sent an email featuring women's merchandise
    "No E-Mail"     - control, sent nothing
Outcomes in the following two weeks: visit (0/1), conversion (0/1), spend ($).

Plan written BEFORE looking at results (see experiments/README.md):
  primary metric : conversion rate, each email arm vs control
  secondary      : visit rate, spend per customer
  alpha          : 0.05 two-sided, Bonferroni-split across the 2 comparisons -> 0.025 each
  checks         : sample-ratio mismatch (SRM), covariate balance
  segments       : exploratory only, Holm-corrected

Run:  python experiments/ab_analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "ab_test" / "hillstrom.csv"
OUT = ROOT / "results"
FIG = ROOT / "reports" / "figures"
OUT.mkdir(exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

ALPHA_FAMILY = 0.05
ARMS = ["Womens E-Mail", "Mens E-Mail"]
CONTROL = "No E-Mail"
ALPHA = ALPHA_FAMILY / len(ARMS)
rng = np.random.default_rng(20080320)

df = pd.read_csv(DATA)
print(f"{len(df):,} customers")

# ---------- 1. Sample ratio mismatch: was the 1/3-1/3-1/3 split respected? ----------
counts = df["segment"].value_counts().reindex([CONTROL] + ARMS)
srm_chi2, srm_p = stats.chisquare(counts.values)
srm = pd.DataFrame({"arm": counts.index, "customers": counts.values})
srm["share"] = srm["customers"] / srm["customers"].sum()
srm.to_csv(OUT / "ab_srm.csv", index=False)
print(f"SRM chi-square p = {srm_p:.3f}")

# ---------- 2. Covariate balance: do the groups look alike before treatment? ----------
balance = df.groupby("segment").agg(
    recency=("recency", "mean"), history=("history", "mean"),
    mens=("mens", "mean"), womens=("womens", "mean"), newbie=("newbie", "mean"),
).reindex([CONTROL] + ARMS).round(3)
balance.to_csv(OUT / "ab_balance.csv")

# ---------- 3. Power: what lift could this test reliably detect? ----------
n_per_arm = int(counts.min())
base_conv = df.loc[df.segment == CONTROL, "conversion"].mean()
power_calc = NormalIndPower()
mde_rows = []
for target_power in (0.8, 0.9):
    # solve for the smallest absolute lift detectable at this n
    lo, hi = 1e-6, 0.05
    for _ in range(60):
        mid = (lo + hi) / 2
        es = proportion_effectsize(base_conv + mid, base_conv)
        p = power_calc.power(es, nobs1=n_per_arm, alpha=ALPHA, ratio=1)
        lo, hi = (lo, mid) if p >= target_power else (mid, hi)
    mde_rows.append({"power": target_power, "alpha": ALPHA, "n_per_arm": n_per_arm,
                     "baseline_conversion": base_conv, "mde_abs": hi, "mde_rel": hi / base_conv})
mde = pd.DataFrame(mde_rows)
mde.to_csv(OUT / "ab_power.csv", index=False)

# ---------- 4. Main effects ----------
def prop_test(x1, n1, x0, n0, alpha):
    p1, p0 = x1 / n1, x0 / n0
    pooled = (x1 + x0) / (n1 + n0)
    se_pooled = np.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n0))
    z = (p1 - p0) / se_pooled
    pval = 2 * stats.norm.sf(abs(z))
    se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    zc = stats.norm.ppf(1 - alpha / 2)
    return p1, p0, p1 - p0, (p1 - p0) - zc * se, (p1 - p0) + zc * se, pval


def bootstrap_diff_ci(a, b, alpha, reps=4000):
    a, b = np.asarray(a), np.asarray(b)
    diffs = np.empty(reps)
    for i in range(reps):
        diffs[i] = rng.choice(a, a.size).mean() - rng.choice(b, b.size).mean()
    return np.quantile(diffs, [alpha / 2, 1 - alpha / 2])


ctrl = df[df.segment == CONTROL]
rows = []
for arm in ARMS:
    t = df[df.segment == arm]
    for metric in ("conversion", "visit"):
        p1, p0, d, lo, hi, pval = prop_test(t[metric].sum(), len(t), ctrl[metric].sum(), len(ctrl), ALPHA)
        rows.append({"arm": arm, "metric": metric, "treatment": p1, "control": p0,
                     "abs_lift": d, "rel_lift": d / p0, "ci_low": lo, "ci_high": hi,
                     "p_value": pval, "significant": pval < ALPHA})
    # spend: Welch t-test for the p-value, bootstrap for the CI (spend is mostly zeros)
    _, pval = stats.ttest_ind(t["spend"], ctrl["spend"], equal_var=False)
    lo, hi = bootstrap_diff_ci(t["spend"], ctrl["spend"], ALPHA)
    d = t["spend"].mean() - ctrl["spend"].mean()
    rows.append({"arm": arm, "metric": "spend_per_customer", "treatment": t["spend"].mean(),
                 "control": ctrl["spend"].mean(), "abs_lift": d, "rel_lift": d / ctrl["spend"].mean(),
                 "ci_low": lo, "ci_high": hi, "p_value": pval, "significant": pval < ALPHA})
effects = pd.DataFrame(rows)
effects.to_csv(OUT / "ab_effects.csv", index=False)
print(effects.round(5).to_string())

# Women's vs Men's email head-to-head on conversion (secondary)
w, m = df[df.segment == "Womens E-Mail"], df[df.segment == "Mens E-Mail"]
h2h = prop_test(w.conversion.sum(), len(w), m.conversion.sum(), len(m), ALPHA_FAMILY)
pd.DataFrame([{"comparison": "Womens vs Mens", "metric": "conversion", "womens": h2h[0],
               "mens": h2h[1], "abs_diff": h2h[2], "ci_low": h2h[3], "ci_high": h2h[4],
               "p_value": h2h[5]}]).to_csv(OUT / "ab_womens_vs_mens.csv", index=False)

# ---------- 5. Exploratory segments (Holm-corrected) ----------
seg_rows = []
for dim in ("history_segment", "newbie", "channel", "zip_code"):
    for level, g in df.groupby(dim):
        c = g[g.segment == CONTROL]
        for arm in ARMS:
            t = g[g.segment == arm]
            p1, p0, d, lo, hi, pval = prop_test(t.conversion.sum(), len(t), c.conversion.sum(), len(c), ALPHA_FAMILY)
            seg_rows.append({"dimension": dim, "level": str(level), "arm": arm, "n_treat": len(t),
                             "n_control": len(c), "treatment": p1, "control": p0, "abs_lift": d,
                             "p_value": pval})
seg = pd.DataFrame(seg_rows)
seg["p_holm"] = multipletests(seg["p_value"], method="holm")[1]
seg["significant_after_holm"] = seg["p_holm"] < ALPHA_FAMILY
seg.to_csv(OUT / "ab_segments.csv", index=False)

# ---------- 6. Charts ----------
BLUE, ORANGE, GREY, INK = "#257de0", "#f47230", "#9c9c9c", "#191919"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#cccccc", "axes.labelcolor": INK, "xtick.color": "#666666",
                     "ytick.color": "#666666"})

fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
for ax, metric, label, scale in zip(axes, ["conversion", "visit", "spend_per_customer"],
                                    ["Conversion lift (pp)", "Visit lift (pp)", "Spend lift ($/customer)"],
                                    [100, 100, 1]):
    sub = effects[effects.metric == metric].reset_index(drop=True)
    y = np.arange(len(sub))
    ax.axvline(0, color=GREY, lw=1)
    for i, r in sub.iterrows():
        color = BLUE if r.arm.startswith("Womens") else ORANGE
        ax.plot([r.ci_low * scale, r.ci_high * scale], [i, i], color=color, lw=2, solid_capstyle="round")
        ax.plot(r.abs_lift * scale, i, "o", color=color, ms=8, mec="white", mew=2)
        ax.annotate(f"{r.abs_lift * scale:+.2f}", (r.abs_lift * scale, i), xytext=(0, 9),
                    textcoords="offset points", ha="center", color=INK, fontsize=9)
    ax.set_yticks(y, [a.replace(" E-Mail", " email") for a in sub.arm])
    ax.set_ylim(-0.7, len(sub) - 0.3)
    ax.set_xlabel(label)
    ax.grid(axis="x", color="#eeeeee")
fig.suptitle(f"Email vs. no email: lift with {1 - ALPHA:.1%} confidence intervals", x=0.01, ha="left", fontsize=12)
fig.tight_layout()
fig.savefig(FIG / "ab_effects.png", dpi=160)
print("saved", FIG / "ab_effects.png")
