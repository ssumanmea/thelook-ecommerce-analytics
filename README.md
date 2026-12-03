# E-commerce Analytics Platform: dbt + BigQuery, Retention Analysis, Repeat-Purchase Model and A/B Testing

An end-to-end analytics project for an online clothing retailer, from raw warehouse tables
to an executive recommendation:

**BigQuery + dbt pipeline** (12 models, 65 data tests, nightly orchestration) →
**analysis** of growth, retention and margin → **90-day repeat-purchase model** →
**A/B test** readout on a real retail experiment → **Streamlit app** → **requirements,
process maps and a one-page VP memo**.

**Tools:** SQL (BigQuery) · dbt · Python (pandas, scikit-learn, SciPy, statsmodels, matplotlib) ·
Streamlit · Altair · GitHub Actions · Git · LLM evaluation

> **Data.** Google's [theLook eCommerce](https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce)
> public BigQuery dataset: 100,000 customers, 125,626 orders, 681,850 web sessions (2019–2026).
> It is **synthetic**, so findings illustrate method rather than describe a real business; patterns
> that are artifacts of the data generator are flagged in the write-up. The A/B test uses a
> separate **real** experiment: Kevin Hillstrom's MineThatData email test (64,000 customers).

---

## Key results

| Area | Result |
|---|---|
| **Data pipeline** | 12 dbt models in a star schema with **65 automated data tests, all passing**, including a revenue reconciliation test across grains. Scheduled nightly with GitHub Actions. |
| **Growth** | **$3.14M** net revenue in the last 12 months, **+85%** year over year, driven by order volume (+87%) while revenue per order slipped ($76.63 → $75.48). Gross margin flat at **51.9%**. |
| **Retention** | Only **34%** of buyers ever reorder; median **235 days** between orders. |
| **Revenue leakage** | **25%** of gross sales never becomes revenue: ~15% of orders cancelled, ~12% of the rest returned. |
| **Predictive model** | 90-day repeat purchase, validated on a later time period: **AUC 0.738**. Top 10% of scores buy at **3.5x** the average rate; the top 20% contains **51%** of next-quarter buyers. |
| **Experiment** | Men's-merchandise email lifted conversion **0.57% → 1.25%** (p < 0.0001) and spend by **$0.77 per customer**; recommended rollout with a follow-up test. |
| **AI evaluation** | Text-to-SQL benchmark: **30 hand-checked business questions** with an execution-accuracy grader, itself verified by **93/93** self-checks. |

📄 **[Findings report](reports/analysis.md)** · 📝 **[VP memo](docs/ba/vp_memo.md)** ·
🧪 **[A/B test write-up](experiments/README.md)** · 📋 **[Requirements](docs/ba/requirements.md)**

![Monthly revenue and margin](reports/figures/monthly_revenue_margin.png)

---

## Architecture

```mermaid
flowchart LR
    A[(theLook raw tables<br/>BigQuery)] --> B[dbt staging<br/>5 views]
    B --> C[dbt intermediate<br/>2 views]
    C --> D[dbt marts<br/>3 facts + 2 dimensions]
    D --> E[Analysis SQL<br/>11 queries]
    D --> F[Point-in-time<br/>feature snapshots]
    F --> G[scikit-learn<br/>model]
    E --> H[Streamlit app]
    G --> H
    J[(Hillstrom email<br/>experiment)] --> K[A/B test analysis] --> H
    D --> M[Text-to-SQL<br/>evaluation harness]
    L[GitHub Actions<br/>nightly] -. dbt build + tests .-> B
```

## Business questions answered

| Question | Answer in |
|---|---|
| How are revenue, orders and margin trending? | [Findings §1](reports/analysis.md#1-revenue-is-growing-fast-margin-is-flat) |
| How many first-time buyers come back, and when? | [Findings §2](reports/analysis.md#2-most-customers-buy-once) |
| Which categories drive revenue and margin? | [Findings §3](reports/analysis.md#3-categories-a-few-drive-revenue-margin-varies-by-20-points) |
| Do acquisition channels or traffic sources differ? | [Findings §4](reports/analysis.md#4-channels-and-funnel-no-meaningful-differences) |
| Which customers will buy in the next 90 days? | [Findings §5](reports/analysis.md#5-who-will-buy-in-the-next-90-days-model), [ml/](ml/) |
| Does a promotional email increase purchases? | [experiments/](experiments/README.md) |

## Project structure

| Folder | What's in it | Skills shown |
|---|---|---|
| [`dbt/`](dbt/) | Staging, intermediate and mart models; schema and custom tests | Data modelling (star schema, grain), SQL, data quality testing |
| [`.github/workflows/`](.github/workflows/) | Nightly `dbt build` | Orchestration, CI |
| [`analysis/`](analysis/) | One SQL file per business question, runner, chart script | Cohort retention, funnels, window functions, data visualization |
| [`ml/`](ml/) | Feature SQL, snapshot builder, training script, saved model | Feature engineering, leakage prevention, out-of-time validation, model evaluation |
| [`experiments/`](experiments/) | A/B test analysis and write-up | Power analysis, SRM checks, hypothesis testing, bootstrap, multiple-testing correction |
| [`app/`](app/) | Streamlit app: dashboard, customer scoring, experiment view | Dashboarding, interactive data apps |
| [`genai/`](genai/) | Text-to-SQL evaluation harness: 30 questions, answer key, tested grader | LLM evaluation, prompt context design |
| [`docs/ba/`](docs/ba/) | Requirements, process maps, executive memo | Business analysis, stakeholder communication |
| [`docs/`](docs/) | Metric definitions, setup guide | Metric governance, documentation |
| [`results/`](results/) | Every CSV/JSON number the reports quote | Reproducibility |
| [`reports/`](reports/) | Findings write-up and figures | Data storytelling |

## Highlights of the approach

- **One definition per metric.** Net revenue, margin, valid order and repeat customer are defined
  once in [`docs/metrics.md`](docs/metrics.md) and computed in exactly one dbt model.
- **Tests catch bad data before it reaches a report.** Uniqueness, not-null, referential
  integrity, accepted values, and custom checks (revenue reconciles between order and item level;
  no customer dropped by a join).
- **Honest model evaluation.** Features use only data before a snapshot date; the model is
  trained on an earlier snapshot and tested on a later one, against a logistic regression baseline.
- **Disciplined experimentation.** Plan written before results; sample-ratio and balance checks;
  minimum detectable effect; Bonferroni for the primary comparisons and Holm for 30 segment cuts.
- **AI measured before it's trusted.** A 30-question answer key and a tested grader score any
  text-to-SQL model on whether its query returns the right result.
- **Data quality findings reported, not hidden:** future-dated records, a zero-discount price field,
  and a 4-order cap per customer in the generator.

## Reproduce

BigQuery steps (dbt build, analysis queries, model features) run in one command from Google
Cloud Shell:

```bash
git clone https://github.com/ssumanmea/thelook-ecommerce-analytics
cd thelook-ecommerce-analytics
bash scripts/cloudshell_run.sh YOUR_GCP_PROJECT_ID
```

Everything else runs from files in the repo:

```bash
pip install -r requirements-analysis.txt
python ml/train.py
python analysis/make_charts.py
python experiments/ab_analysis.py
pip install -r app/requirements.txt && streamlit run app/streamlit_app.py
```

Local dbt setup and the scheduled workflow: [`docs/setup_gcp.md`](docs/setup_gcp.md).
No credentials are stored in this repository.

## License

MIT
