# Requirements: e-commerce performance reporting

**Owner:** Analytics · **Stakeholder:** VP of E-commerce · **Status:** Delivered (v1)
**Data:** theLook eCommerce (synthetic) in BigQuery

## 1. Problem

The e-commerce team reports revenue from spreadsheet exports that are pulled by hand each
month. Numbers differ between people because each person applies slightly different rules
(Do returns count? Cancelled orders?). Nobody can answer "which customers are about to buy
again?" or "did that email work?" with confidence.

## 2. Goals

1. One trusted, automatically refreshed source for core e-commerce metrics.
2. Metric definitions written down once and used everywhere.
3. A ranked list of customers likely to buy again, for retention campaigns.
4. A repeatable way to judge marketing experiments.

**Out of scope for v1:** real-time data, marketing spend and ROAS (no spend data exists),
inventory and supply chain.

## 3. Stakeholders

| Stakeholder | Needs | How v1 serves them |
|---|---|---|
| VP of E-commerce | Monthly trend, where growth comes from, what to do next | Dashboard + one-page memo |
| CRM / retention manager | Who to target, and whether campaigns work | Repeat-purchase scores, A/B test framework |
| Merchandising | Which categories earn margin, which get returned | Category revenue / margin / return view |
| Analysts | Clean tables they can trust | dbt marts with tests, metric doc |

## 4. Business questions → where they're answered

| # | Question | Answered in |
|---|---|---|
| BQ1 | How are revenue, orders and margin trending month to month? | `results/monthly_kpis.csv`, dashboard |
| BQ2 | Where do website visitors drop out of the funnel, by traffic source? | `results/funnel_by_source.csv` |
| BQ3 | How many first-time buyers come back, and when? | `results/cohort_retention.csv`, `results/repeat_timing.csv` |
| BQ4 | Which categories drive revenue and margin, and which are returned most? | `results/category_performance.csv` |
| BQ5 | Which acquisition channels bring the most valuable customers? | `results/channel_performance.csv` |
| BQ6 | Which customers are most likely to buy in the next 90 days? | `ml/`, Streamlit app |
| BQ7 | Does a promotional email increase purchases enough to send it? | `experiments/` |

## 5. Functional requirements

| ID | Requirement | Acceptance criteria | Status |
|---|---|---|---|
| FR1 | Clean, documented order, item, session, customer and product tables | 5 marts in BigQuery; every primary key tested unique and not null | Done |
| FR2 | Refresh nightly without manual work | GitHub Actions runs `dbt build` daily; failure is visible in the Actions tab | Done (activates when GCP secret is added) |
| FR3 | Revenue must reconcile across grains | Automated test: order-level total = item-level total | Done |
| FR4 | Single metric definitions | `docs/metrics.md`; each metric computed in exactly one model | Done |
| FR5 | Dashboard covering BQ1–BQ5 | Streamlit dashboard tab, reading only from mart outputs | Done |
| FR6 | Repeat-purchase score | Evaluated on a later time period than it was trained on; AUC and top-decile lift reported | Done |
| FR7 | Experiment readout template | Power, sample-ratio check, CI, multiple-testing correction, decision | Done |
| FR8 | Plain-English questions answered by AI (pilot) | Any model must be measured against 30 hand-answered questions before use | Evaluation harness and answer key done |

## 6. Non-functional requirements

- **Cost:** must run on free tiers (BigQuery sandbox, GitHub Actions, Streamlit Community Cloud).
- **Privacy:** names, emails, street addresses and IPs are dropped at the staging layer.
- **Reproducibility:** every number in the memo is produced by code in the repo.
- **Transparency:** the dataset is synthetic, and every output says so.

## 7. Assumptions and risks

| Item | Mitigation |
|---|---|
| theLook is synthetic, so patterns may not behave like a real store | State it everywhere; focus the value on method and tooling |
| Sandbox tables expire after 60 days | Nightly rebuild recreates them |
| Returned orders count as orders (judgment call) | Documented in `docs/metrics.md`; easy to change in one place |
