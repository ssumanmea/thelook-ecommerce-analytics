# Lesson 4: The repeat-purchase model and the Streamlit app

**Goal:** understand how to frame a prediction problem honestly, build features without
leaking the future, and judge a model the way a business would.

**Files:** `ml/sql/customer_features.sql`, `ml/build_features.py`, `ml/train.py`,
`app/streamlit_app.py`. Results: `results/ml_metrics.json`, `results/ml_deciles.csv`,
[reports/analysis.md](../../reports/analysis.md).

---

## 1. Framing: what exactly are we predicting?

> For a customer who has bought at least once, will they place another valid order in the
> **next 90 days**?

Every word matters. "Valid" excludes cancelled orders (see `docs/metrics.md`). "90 days"
fits the repeat-timing analysis from Lesson 3. The business use: rank customers so the CRM
team emails the ones most likely to respond, or tries to win back the ones least likely.

## 2. Point-in-time snapshots and leakage

**Leakage** means letting the model see information it wouldn't have at prediction time.
It produces great test scores and a useless model.

The fix is a **snapshot date** (`@cutoff` in the SQL). For a snapshot:
- **Features** use only data *before* the cutoff: recency, frequency, spend, sessions...
- **The label** uses only the 90 days *after* the cutoff.

We build two snapshots: **train** (cutoff 180 days before this month) and **test** (cutoff
90 days before this month). Training on the older one and testing on the newer one is an
**out-of-time** test, the honest way to evaluate anything that will be used in the future.
A random 80/20 split would mix time periods and overstate performance.

## 3. Features (RFM and friends)

You did RFM segmentation in your 2025 internship. Here it becomes model input:

| Feature | Idea |
|---|---|
| `recency_days` | Days since last order. Usually the strongest signal. |
| `frequency` | Valid orders so far. |
| `monetary`, `avg_order_value` | Spend so far. |
| `orders_last_90d`, `revenue_last_90d` | Recent momentum. |
| `sessions_last_30d`, `cart_sessions_last_90d` | Browsing behaviour before buying. |
| `order_return_rate`, `distinct_categories`, `avg_discount_rate` | How they shop. |
| `tenure_days`, `age`, `gender`, `country`, `acquisition_channel` | Who they are. |

## 4. Two models, compared fairly

- **Logistic regression**: a straight-line model on scaled features. Simple, explainable,
  probabilities are usually well calibrated. Always build a baseline like this first.
- **Histogram gradient boosting**: many small decision trees, each fixing the last one's
  errors. Captures non-linear effects (e.g. recency matters a lot until ~60 days, then flattens).

Both see exactly the same features and are judged on the same test snapshot.

## 5. Metrics a business understands

- **ROC AUC**: the chance the model ranks a random buyer above a random non-buyer.
  0.5 = coin flip, 1.0 = perfect.
- **Base rate**: what share of customers actually bought. A model is only useful relative to this.
- **Top-decile lift**: buy rate among the top 10% of scores ÷ base rate. "If we email the
  top 10%, they're X times more likely to buy than average." This is the number to put in
  a memo.
- **Calibration**: when the model says 20%, do ~20% buy? Matters if you use the probability
  itself, e.g. for expected-revenue calculations.
- **Permutation importance**: shuffle one feature and see how much AUC drops.

Be honest about what you see. If AUC is modest, say so: on synthetic data with random
behaviour, there may simply not be much signal to find. Reporting that clearly is a
strength in interviews, not a weakness.

## 6. Do it yourself

```bash
python ml/build_features.py   # needs BigQuery: writes data/ml/*.parquet
python ml/train.py            # no BigQuery needed: trains, evaluates, saves charts
streamlit run app/streamlit_app.py
```

**Deploy the app (free):** go to <https://share.streamlit.io>, sign in with GitHub, click
*Create app*, pick this repo, branch `main`, main file `app/streamlit_app.py`. Advanced
settings → Python 3.11. It installs `app/requirements.txt` automatically.

## 7. Exercises

1. **Leak on purpose.** In `customer_features.sql`, change `order_date < @cutoff` in
   `orders_before` to `order_date < date_add(@cutoff, interval 90 day)`. Rebuild features and
   retrain. What happens to AUC, and why is that result fake? Undo it.
2. **Drop the strongest feature.** Remove the top feature from `NUMERIC` in `train.py`
   and retrain. How much does AUC fall?
3. **Business translation.** Using `results/ml_deciles.csv`, answer: if marketing can only
   contact 20% of customers, what share of next-90-day buyers would they reach?

## 8. What you can say

> "I built a 90-day repeat-purchase model with point-in-time features from BigQuery,
> evaluated out-of-time against a logistic baseline, and served it in a Streamlit app."
> Then quote AUC and top-decile lift from **your** `results/ml_metrics.json`.
