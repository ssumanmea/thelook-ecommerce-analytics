# Lesson 3: Analysis, charts and the dashboard

**Goal:** turn the marts into answers a VP can act on, and be able to explain how each
number was calculated.

**Files:** `analysis/sql/*.sql` (one question per file), `analysis/run_analysis.py`
(runs them, saves `results/*.csv`), `analysis/make_charts.py` (draws `reports/figures/*.png`),
`app/streamlit_app.py` (the interactive dashboard). Findings: [reports/analysis.md](../../reports/analysis.md).

---

## 1. One question per query

Each SQL file answers exactly one business question and says so in its first comment.
That makes it easy to review, test and reuse. Open `analysis/sql/monthly_kpis.sql`:

- `where order_date < date_trunc(current_date(), month)` drops the **current, unfinished
  month**. Leaving it in is a classic mistake: the last point always looks like a crash.
- `safe_divide(sum(gross_margin), sum(net_revenue))` is a ratio of sums. Never average
  per-order percentages.

## 2. Cohort retention, the most-asked analytics interview question

A **cohort** is a group of customers who started in the same period. Here: customers whose
first valid order was in the same month. For each cohort we count how many ordered again
1, 2, 3 ... months later, divided by the cohort's size.

Read `analysis/sql/cohort_retention.sql` CTE by CTE:
1. `valid`: one row per valid order with its month.
2. `cohort`: each customer's first month (`min(order_month)`).
3. `activity`: for each customer and month they were active, how many months since their first.
4. `sizes`: customers per cohort.

Then the final select divides. Practice explaining this out loud in under a minute. Interviewers
ask it constantly.

## 3. Funnels

`fct_sessions` already has `reached_product`, `reached_cart`, `reached_purchase` flags, so
a funnel is just `avg(cast(flag as int64))` per step. The useful number is usually the
**step-to-step** rate (`cart_to_purchase`) because it tells you *where* people drop.

## 4. Charts that don't mislead

Rules applied in `make_charts.py`:
- **Never two y-axes.** Revenue and margin % are drawn as two stacked panels.
- **One colour for one series**; a second colour only when there's a second thing to compare.
- **Heatmaps use one hue, light to dark** (cohort chart).
- Label the few numbers that matter, not every point.

## 5. Do it yourself

```bash
export GCP_PROJECT_ID=thelook-analytics-516422 DBT_BQ_DATASET=dbt_prod
pip install -r requirements-analysis.txt
python analysis/run_analysis.py     # writes results/*.csv from BigQuery
python analysis/make_charts.py      # writes reports/figures/*.png
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py  # opens the dashboard in your browser
```

## 6. Exercises

1. **New question.** Write `analysis/sql/brand_returns.sql`: the 10 brands with the highest
   return rate among brands with at least 500 items sold. Rerun `run_analysis.py`.
2. **Find a bug on purpose.** Remove the "complete months only" filter from `monthly_kpis.sql`,
   rerun, and redraw the chart. What happens to the last point? Put the filter back.
3. **Explain a finding.** Pick one chart in `reports/figures/` and write three sentences for a
   VP: what it shows, why it matters, what you'd do. Use numbers from the CSV, not the chart.

## 7. What you can say after this lesson

> "I wrote the analysis layer as one-question SQL files over dbt marts, including monthly
> cohort retention and funnel conversion by traffic source, and built a Streamlit dashboard
> on top of it."
