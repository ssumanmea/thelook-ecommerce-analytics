# theLook E-commerce Analytics Platform

An end-to-end analytics project on an online clothing store: a tested, scheduled
**dbt + BigQuery** pipeline, an analysis of growth, retention and margin, a **90-day
repeat-purchase model** served in a **Streamlit** app, an **A/B test** readout on a real
retailer experiment, an evaluated **AI text-to-SQL** harness, and **business-analysis docs**
that turn it into decisions.

> **Data note.** The main dataset is Google's
> [theLook eCommerce](https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce)
> public dataset. It is **synthetic** (generated, not real customers), so results show method,
> not facts about a real business. The A/B test uses a separate, **real** experiment
> (Hillstrom MineThatData, 64,000 customers). All numbers below come from code in this repo,
> run on 3 Dec 2026.

## Results at a glance

| Area | Result |
|---|---|
| Pipeline | 12 dbt models + **65 data tests, all passing** (77/77 nodes), incl. a revenue reconciliation test. Nightly GitHub Actions run. |
| Growth | **$3.14M** net revenue in the last 12 months, **+85%** year over year; margin flat at **51.9%**. |
| Retention | **34%** of buyers ever reorder; median **235 days** between orders. |
| Leakage | **25%** of gross sales lost to cancellations (~15% of orders) and returns (~12%). |
| Model | 90-day repeat purchase, out-of-time test: **AUC 0.738**, top 10% buy at **3.5x** the average; top 20% contains **51%** of next-quarter buyers. |
| A/B test | Men's email lifted conversion **0.57% → 1.25%** (p < 0.0001) and spend by **$0.77 per customer**. Recommended rollout. |

Full write-up: **[reports/analysis.md](reports/analysis.md)** · Executive memo:
**[docs/ba/vp_memo.md](docs/ba/vp_memo.md)** · Experiment: **[experiments/README.md](experiments/README.md)**

![Monthly revenue and margin](reports/figures/monthly_revenue_margin.png)

## Architecture

```mermaid
flowchart LR
    A[(theLook public data<br/>BigQuery)] --> B[dbt staging<br/>5 views + tests]
    B --> C[dbt intermediate<br/>2 views]
    C --> D[dbt marts<br/>3 facts + 2 dims]
    D --> E[Analysis SQL<br/>+ charts]
    D --> F[Point-in-time features]
    F --> G[scikit-learn model]
    E --> H[Streamlit app]
    G --> H
    D --> I[Text-to-SQL eval<br/>30 questions]
    J[(Real A/B test data)] --> K[Experiment analysis] --> H
    L[GitHub Actions<br/>nightly] -. dbt build .-> B
```

## What each part shows

| Module | Folder | Skills |
|---|---|---|
| Data pipeline | [`dbt/`](dbt/) | BigQuery, dbt modelling (star schema), data tests, GitHub Actions orchestration |
| Analysis | [`analysis/`](analysis/), [`reports/`](reports/) | Cohort retention, funnels, margin analysis, chart design |
| Dashboard + app | [`app/`](app/) | Streamlit: KPI dashboard, customer scoring, experiment view |
| Repeat-purchase model | [`ml/`](ml/) | Leakage-free features, out-of-time validation, baseline vs. boosted model, calibration |
| A/B test | [`experiments/`](experiments/) | Power/MDE, SRM and balance checks, z-tests, bootstrap, Bonferroni/Holm, decision |
| Text-to-SQL | [`genai/`](genai/) | LLM SQL generation with a 30-question execution-accuracy benchmark |
| Business analysis | [`docs/ba/`](docs/ba/) | Requirements, before/after process maps, executive memo |

## Lessons

Six beginner-friendly lessons walk through every part, with commands and exercises:
[docs/lessons/](docs/lessons/).

## Run it yourself

**Everything that touches BigQuery** runs in one command from Google Cloud Shell (free,
already logged in):

```bash
git clone https://github.com/ssumanmea/thelook-ecommerce-analytics
cd thelook-ecommerce-analytics
bash scripts/cloudshell_run.sh YOUR_GCP_PROJECT_ID   # dbt build, analysis, ML features, gold answers
```

**Everything else** runs from files in the repo:

```bash
pip install -r requirements-analysis.txt
python ml/train.py                 # model + metrics + charts
python analysis/make_charts.py     # analysis charts
python experiments/ab_analysis.py  # A/B test
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

Local dbt setup and the nightly GitHub Actions secret: [docs/setup_gcp.md](docs/setup_gcp.md).

## Roadmap status

- [x] Weeks 1–2: dbt staging, intermediate and mart models; 65 tests; nightly workflow; metric definitions
- [x] Week 3: 11 analysis queries, 6 charts, Streamlit dashboard
- [x] Week 4: 90-day repeat-purchase model, Streamlit scoring app
- [x] Week 5: A/B test on a real experiment; text-to-SQL harness and gold answers
- [ ] Week 5: run the text-to-SQL scoring (needs an Anthropic API key, see [genai/README.md](genai/README.md))
- [x] Week 6: requirements, process map, VP memo
- [ ] Deploy the app on Streamlit Community Cloud (steps in [lesson 4](docs/lessons/04_week4_model.md))
- [ ] Add `GCP_SA_KEY` secret so the nightly run goes live (steps in [setup_gcp.md](docs/setup_gcp.md))

## Repo layout

```
dbt/                 dbt project (staging → intermediate → marts, tests)
analysis/            one-question SQL files, runner, chart script
ml/                  feature SQL, snapshot builder, training script, saved model
app/                 Streamlit app (dashboard, scoring, A/B test)
experiments/         A/B test analysis and write-up
genai/               text-to-SQL questions, schema, evaluator
results/             every CSV/JSON output the reports quote
reports/             findings write-up and figures
data/                ML snapshots and the A/B test dataset
docs/                setup, metric definitions, BA docs, lessons
scripts/             Cloud Shell one-shot runner
```

No credentials are stored in this repo. License: MIT.
