"""theLook analytics app: dashboard, repeat-purchase scoring, and A/B test results.

Runs entirely from files committed in the repo (no BigQuery login needed):
    pip install -r app/requirements.txt
    streamlit run app/streamlit_app.py
"""
import json
from pathlib import Path

import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
BLUE, ORANGE = "#257de0", "#f47230"

st.set_page_config(page_title="theLook e-commerce analytics", layout="wide")
st.title("theLook e-commerce analytics")
st.caption("Built on Google's theLook public dataset, which is synthetic (generated) data. "
           "The A/B test tab uses a separate, real retailer experiment.")


@st.cache_data
def csv(name, **kw):
    return pd.read_csv(RES / f"{name}.csv", **kw)


@st.cache_resource
def load_model():
    return joblib.load(ROOT / "ml" / "model.joblib")


tab_dash, tab_model, tab_ab = st.tabs(["Dashboard", "Repeat-purchase model", "A/B test"])

# ------------------------------------------------------------------ dashboard
with tab_dash:
    k = csv("monthly_kpis", parse_dates=["month"])
    months = st.select_slider("Months shown", options=[12, 24, 36, 60], value=24)
    kk = k[k["month"] > k["month"].max() - pd.DateOffset(months=months)]
    last, prev = k.iloc[-1], k.iloc[-13] if len(k) > 13 else k.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Net revenue, {last.month:%b %Y}", f"${last.net_revenue:,.0f}",
              f"{last.net_revenue / prev.net_revenue - 1:+.0%} vs. a year earlier")
    c2.metric("Valid orders", f"{last.valid_orders:,.0f}",
              f"{last.valid_orders / prev.valid_orders - 1:+.0%} vs. a year earlier")
    c3.metric("Gross margin %", f"{last.gross_margin_pct:.1%}")
    c4.metric("Net revenue per order", f"${last.net_revenue_per_order:,.2f}")

    hover = alt.selection_point(fields=["month"], nearest=True, on="pointerover", empty=False)
    base = alt.Chart(kk).encode(x=alt.X("month:T", title=None))
    line = base.mark_line(color=BLUE, strokeWidth=2).encode(y=alt.Y("net_revenue:Q", title="Net revenue ($)"))
    pts = base.mark_point(size=60, filled=True, color=BLUE).encode(
        opacity=alt.condition(hover, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("month:T", format="%b %Y"), alt.Tooltip("net_revenue:Q", format="$,.0f"),
                 alt.Tooltip("valid_orders:Q", format=","), alt.Tooltip("gross_margin_pct:Q", format=".1%")],
    ).add_params(hover)
    st.subheader("Monthly net revenue")
    st.altair_chart(line + pts, use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Funnel by traffic source (last 12 months)")
        f = csv("funnel_by_source")
        f = f[f.traffic_source != "ALL"].melt(id_vars="traffic_source", value_vars=["pct_product", "pct_cart", "pct_purchase"],
                                              var_name="step", value_name="share")
        f["step"] = f["step"].map({"pct_product": "1 product", "pct_cart": "2 cart", "pct_purchase": "3 purchase"})
        st.altair_chart(alt.Chart(f).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("share:Q", axis=alt.Axis(format="%"), title="Share of sessions"),
            y=alt.Y("traffic_source:N", title=None), yOffset="step:N",
            color=alt.Color("step:N", scale=alt.Scale(range=["#9fc6f2", BLUE, ORANGE]), title="Step"),
            tooltip=["traffic_source", "step", alt.Tooltip("share:Q", format=".1%")]), use_container_width=True)
    with right:
        st.subheader("Category revenue and margin (last 12 months)")
        cat = csv("category_performance")
        st.altair_chart(alt.Chart(cat).mark_circle(size=120, color=BLUE, stroke="white", strokeWidth=2).encode(
            x=alt.X("net_revenue:Q", title="Net revenue ($)"),
            y=alt.Y("gross_margin_pct:Q", axis=alt.Axis(format="%"), title="Gross margin %", scale=alt.Scale(zero=False)),
            tooltip=["category", alt.Tooltip("net_revenue:Q", format="$,.0f"),
                     alt.Tooltip("gross_margin_pct:Q", format=".1%"), alt.Tooltip("return_rate:Q", format=".1%")]),
            use_container_width=True)

    st.subheader("Cohort retention (% ordering again N months after first order)")
    coh = csv("cohort_retention", parse_dates=["cohort_month"])
    coh = coh[(coh.months_since_first.between(1, 12)) & (coh.cohort_month >= coh.cohort_month.max() - pd.DateOffset(months=11))]
    st.altair_chart(alt.Chart(coh).mark_rect().encode(
        x=alt.X("months_since_first:O", title="Months after first order"),
        y=alt.Y("yearmonth(cohort_month):O", title="First-order cohort"),
        color=alt.Color("retention_rate:Q", scale=alt.Scale(scheme="blues"), legend=alt.Legend(format="%")),
        tooltip=[alt.Tooltip("yearmonth(cohort_month):O", title="cohort"), "months_since_first",
                 alt.Tooltip("retention_rate:Q", format=".2%"), "cohort_size"]), use_container_width=True)
    with st.expander("Data tables"):
        st.dataframe(k, use_container_width=True)
        st.dataframe(csv("channel_performance"), use_container_width=True)

# ------------------------------------------------------------------ model
with tab_model:
    m = json.loads((RES / "ml_metrics.json").read_text())
    chosen = m["chosen_model"]
    mm = m["models"][chosen]
    st.markdown(f"**Question:** will a customer place another order in the next 90 days? "
                f"Trained on the snapshot of {m['train_snapshot']}, tested on {m['test_snapshot']} "
                f"(later in time, so the test is honest). Model: **{chosen.replace('_', ' ')}**.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("ROC AUC (test)", f"{mm['roc_auc']:.3f}")
    c2.metric("Base buy rate", f"{m['test_positive_rate']:.1%}")
    c3.metric("Buy rate in top 10%", f"{mm['top_decile_precision']:.1%}")
    c4.metric("Top-decile lift", f"{mm['top_decile_lift']:.1f}x")

    bundle = load_model()
    model, numeric, categorical = bundle["model"], bundle["numeric"], bundle["categorical"]
    scored = pd.read_parquet(ROOT / "app" / "data" / "scored_customers.parquet")

    st.subheader("Score a customer")
    st.caption("Start from a real (synthetic) customer and change their history to see how the prediction moves.")
    pick = st.selectbox("Customer", scored.sort_values("score", ascending=False)["user_id"].head(300))
    row = scored[scored.user_id == pick].iloc[0].copy()
    a, b, c = st.columns(3)
    row["frequency"] = a.number_input("Valid orders so far", 1, 50, int(row["frequency"]))
    row["recency_days"] = b.number_input("Days since last order", 0, 3000, int(row["recency_days"]))
    row["sessions_last_30d"] = c.number_input("Website sessions, last 30 days", 0, 100, int(row["sessions_last_30d"]))
    row["country_group"] = row["country"] if row["country"] in bundle["top_countries"] else "Other"
    X = pd.DataFrame([row[numeric + categorical]])
    X[numeric] = X[numeric].astype(float)
    p = model.predict_proba(X)[0, 1]
    st.metric("Probability of buying in the next 90 days", f"{p:.1%}",
              f"{p / m['test_positive_rate']:.1f}x the average customer", delta_color="off")

    st.subheader("Highest-scoring customers (sample of 5,000 from the test snapshot)")
    st.dataframe(scored.sort_values("score", ascending=False)
                 [["user_id", "score", "frequency", "recency_days", "monetary", "sessions_last_30d", "acquisition_channel", "country"]]
                 .head(50).style.format({"score": "{:.1%}", "monetary": "${:,.0f}"}), use_container_width=True)
    dec = csv("ml_deciles")
    st.altair_chart(alt.Chart(dec).mark_bar(color=BLUE, cornerRadiusEnd=4).encode(
        x=alt.X("decile:O", title="Score decile (1 = highest)"),
        y=alt.Y("buy_rate:Q", axis=alt.Axis(format="%"), title="Actual buy rate"),
        tooltip=["decile", alt.Tooltip("buy_rate:Q", format=".1%"), alt.Tooltip("cum_share_of_buyers:Q", format=".0%")]),
        use_container_width=True)

# ------------------------------------------------------------------ A/B test
with tab_ab:
    st.markdown("**Real experiment:** 64,000 customers of an online retailer were randomly sent a men's email, "
                "a women's email, or no email (Hillstrom MineThatData, 2008).")
    eff = csv("ab_effects")
    metric = st.radio("Metric", ["conversion", "visit", "spend_per_customer"], horizontal=True)
    e = eff[eff.metric == metric].copy()
    scale = 1 if metric == "spend_per_customer" else 100
    for col in ("abs_lift", "ci_low", "ci_high"):
        e[col] = e[col] * scale
    unit = "$ per customer" if scale == 1 else "percentage points"
    st.altair_chart(
        alt.Chart(e).mark_rule(strokeWidth=3).encode(
            x=alt.X("ci_low:Q", title=f"Lift vs. no email ({unit}), 97.5% CI"), x2="ci_high:Q",
            y=alt.Y("arm:N", title=None), color=alt.Color("arm:N", scale=alt.Scale(range=[ORANGE, BLUE]), legend=None))
        + alt.Chart(e).mark_point(size=120, filled=True).encode(
            x="abs_lift:Q", y="arm:N", color=alt.Color("arm:N", scale=alt.Scale(range=[ORANGE, BLUE]), legend=None),
            tooltip=["arm", alt.Tooltip("abs_lift:Q", format=".3f"), alt.Tooltip("p_value:Q", format=".2g")])
        + alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#9c9c9c").encode(x="x:Q"),
        use_container_width=True)
    st.dataframe(eff.round(5), use_container_width=True)
    st.markdown("Full write-up: `experiments/README.md`.")
