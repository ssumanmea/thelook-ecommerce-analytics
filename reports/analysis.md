# Findings: theLook e-commerce analysis

**Data:** `bigquery-public-data.thelook_ecommerce`, built into dbt marts in project
`thelook-analytics-516422` on **3 Dec 2026**. theLook is **synthetic**: these findings
demonstrate method, not facts about a real store. Several patterns below are clearly
artifacts of how the data is generated, and they're called out as such.

Every number comes from a file in [`results/`](../results/), produced by the code in
`analysis/`, `ml/` and `experiments/`.

## Data at a glance

| Table | Rows | Date range |
|---|---|---|
| fct_orders | 125,626 | Jan 2019 – Dec 2026 |
| fct_order_items | 181,850 | Jan 2019 – Dec 2026 |
| fct_sessions | 681,850 | Jan 2019 – Dec 2026 |
| dim_customers | 100,000 | signups Jan 2019 – Dec 2026 |
| dim_products | 29,120 | |

**Pipeline health:** `dbt build` ran **77 nodes (12 models + 65 data tests), all passing**
(`results/dbt_build_log.txt`). The first run caught one broken test (BigQuery doesn't allow
`WHERE` without `FROM`); it was fixed and rerun.

**Data quality notes found along the way**
- Some order items are timestamped a few days in the future (latest 6 Dec 2026, run on 3 Dec).
  The "complete months only" filter in every query keeps them out.
- `sale_price` always equals `retail_price`, so the discount rate is 0 everywhere. The
  discount feature carries no information.
- No customer has more than 4 orders, and customers with 4 orders never order again. That's
  a cap in the data generator, not behaviour.

## 1. Revenue is growing fast; margin is flat

![Monthly revenue and margin](figures/monthly_revenue_margin.png)

- **Last 12 complete months (Dec 2025 – Nov 2026): $3.14M net revenue, up 85% on the
  previous 12 months ($1.70M).** Valid orders grew 87% (22,189 → 41,579).
- Growth is from **more orders, not bigger ones**: net revenue per order slipped from
  $76.63 to $75.48.
- **Gross margin is flat at 51.9%**, month after month.
- **November 2026 jumped 60% over October** ($549k vs. $344k). With no marketing data we
  can't say why, and the generator itself ramps up toward the present. Don't build a
  forecast on that spike without checking it.
- **A quarter of gross merchandise value never becomes revenue**: about 15% of orders are
  cancelled and about 12% of the rest are returned (25% of GMV lost, last 12 months).

## 2. Most customers buy once

![Cohort retention](figures/cohort_retention.png)

- **33.7% of buyers ever place a second valid order** (`channel_performance.csv`).
- Only **2.5–4.4% of a cohort orders again in any given month** after their first order
  (average month-1 retention across cohorts: 4.4%; month 12: 2.6%).
- Recent cohorts retain better (Oct 2026: 13.4% in month 1, vs. ~3% a year earlier).
  This matches the model finding below that newer accounts are much more likely to buy,
  most likely a property of how theLook generates orders soon after signup.
- Repeat orders are spread out: the median gap between orders is **235 days**; 14% of
  repeat orders come within 30 days, 37% after more than a year (`repeat_timing.csv`).

![Time between orders](figures/repeat_timing.png)

## 3. Categories: a few drive revenue, margin varies by 20 points

![Category revenue and margin](figures/category_revenue_margin.png)

- **Outerwear & Coats, Jeans and Sweaters make up 31% of net revenue** (last 12 months).
- Margin ranges from **37% (Clothing Sets) to 62% (Blazers & Jackets)**. Jeans are the #2
  revenue category but below-average margin (46%); Suits & Sport Coats and Accessories earn
  60%.
- Item return rates sit in a narrow 10–14% band for every category.

## 4. Channels and funnel: no meaningful differences

![Channel value](figures/channel_value.png)

- Every acquisition channel has the same profile: ~72% of signups order, ~34% of buyers
  repeat, ~$111–114 net revenue per buyer. Search brings 70% of customers.
- The web funnel is identical across traffic sources too (77% of sessions reach the cart,
  53% purchase). Every session contains a product view, and over half end in a purchase,
  which no real store sees: the generator mostly creates sessions that lead to purchases.
- Delivery speed doesn't change return rates (28% of delivered orders returned, at every speed).

**What this means:** on this data, the levers that differ are *product mix* (margin by
category) and *customer recency/tenure* (who buys next), not channel or funnel. On real
data, channel and funnel would be the first things to recheck.

## 5. Who will buy in the next 90 days? (model)

![Model evaluation](figures/ml_evaluation.png)

Trained on the 4 Jun 2026 snapshot (56,702 customers), tested on the later 2 Sep 2026 snapshot
(62,525 customers, 7.1% bought within 90 days).

| Model | ROC AUC | Buy rate in top 10% | Top-decile lift |
|---|---|---|---|
| Logistic regression (baseline) | 0.725 | 24.2% | 3.4x |
| **Gradient boosting (chosen)** | **0.738** | **25.0%** | **3.5x** |

- **Contacting the top 20% of scores would reach 51% of next-quarter buyers**; the top 10%
  reaches 35% (`ml_deciles.csv`).
- Calibration is good: predicted probabilities track observed rates.
- **Tenure dominates** (shuffling it drops AUC by 0.21). Customers who signed up in the
  last 30 days bought again 50% of the time, vs. 3% for those who signed up over 4 years ago.
  Frequency and recent sessions add a little; demographics add nothing.
- Gradient boosting only beats the simple baseline by 0.013 AUC. In production the
  logistic model would be a reasonable choice for explainability.

![Feature importance](figures/ml_feature_importance.png)

## 6. A/B test (real experiment, separate dataset)

The men's email doubled conversion (0.57% → 1.25%) and added $0.77 of spend per customer
emailed. Full write-up: [experiments/README.md](../experiments/README.md).
