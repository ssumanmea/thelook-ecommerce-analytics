# theLook E-commerce Analytics Platform

An end-to-end analytics project on a realistic online clothing store: a tested, scheduled
**dbt + BigQuery** pipeline, a **BI dashboard**, a **90-day repeat-purchase model** served in
**Streamlit**, a separate **A/B-test analysis** on real experiment data, an evaluated
**AI text-to-SQL** step, and **business-analysis docs** that tie it to decisions.

> **Data note.** The main dataset is Google's
> [theLook eCommerce](https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce)
> public dataset (`bigquery-public-data.thelook_ecommerce`). It is **synthetic**: generated
> data that looks like a real store, not real customers. Findings show method, not facts
> about a real business. The A/B-test module uses a separate, real public dataset (cited there).

**Status:** Weeks 1–2 code written; first BigQuery run pending. Results and metrics will be added here only once they've been
produced by code in this repo.

## Architecture

```mermaid
flowchart LR
    A[(theLook public data<br/>BigQuery)] --> B[dbt staging<br/>views + tests]
    B --> C[dbt intermediate]
    C --> D[dbt marts<br/>facts + dimensions]
    D --> E[Looker Studio dashboard]
    D --> F[scikit-learn<br/>repeat-purchase model]
    F --> G[Streamlit app]
    D --> H[AI text-to-SQL<br/>+ 30-question eval]
    I[(Public A/B test data)] --> J[Experiment analysis]
    K[GitHub Actions<br/>nightly] -. runs .-> B
```

## What each part shows

| Module | Folder | Skills it demonstrates |
|---|---|---|
| Data pipeline | [`dbt/`](dbt/) | BigQuery (cloud warehouse), dbt modelling, data-quality tests, orchestration with GitHub Actions |
| Dashboard | [`dashboard/`](dashboard/) | KPI design, single source of metric definitions, funnel and cohort analysis |
| Repeat-purchase model | [`ml/`](ml/), [`app/`](app/) | Feature engineering without leakage, scikit-learn, evaluation, deployment |
| A/B test | [`experiments/`](experiments/) | Power analysis, hypothesis testing, ship/no-ship recommendation |
| Ask-your-data | [`genai/`](genai/) | LLM text-to-SQL with an honest, measured evaluation |
| BA docs | [`docs/ba/`](docs/ba/) | Requirements, process mapping, executive memo |

## 6-week roadmap

- [ ] **Weeks 1–2: Pipeline**
  - [x] Repo, dbt project, staging models for orders, order items, users, products, events
  - [x] Source and model tests (unique, not null, relationships, accepted values, custom checks)
  - [x] Nightly GitHub Actions workflow (activates once GCP secrets are added)
  - [ ] Create GCP project and run `dbt build` successfully ([setup guide](docs/setup_gcp.md))
  - [x] Intermediate models and marts: `fct_orders`, `fct_order_items`, `fct_sessions`, `dim_customers`, `dim_products`
  - [x] Metric definitions in one place ([docs/metrics.md](docs/metrics.md))
  - [ ] dbt docs site with lineage graph
- [ ] **Week 3: Dashboard and analysis**
  - [ ] Revenue, funnel conversion, monthly cohort retention, product margin
  - [ ] Short written analysis of what the data shows
- [ ] **Week 4: Model and app**
  - [ ] 90-day repeat-purchase model, time-based holdout, baseline vs. tuned model
  - [ ] Streamlit app deployed on Streamlit Community Cloud
- [ ] **Week 5: Experimentation and GenAI**
  - [ ] A/B test on a real public dataset: power, significance, guardrails, decision
  - [ ] Text-to-SQL step scored on 30 hand-answered questions (drop first if short on time)
- [ ] **Week 6: Business docs and polish**
  - [ ] Requirements doc, process map, one-page VP memo
  - [ ] Final README with results, screenshots and resume bullets

## Repo layout

```
.
├── dbt/                    dbt project (BigQuery)
│   ├── models/staging/     1:1 cleaned views over the raw tables
│   ├── models/intermediate/
│   ├── models/marts/       facts and dimensions used downstream
│   ├── tests/              custom (singular) data tests
│   └── profiles.example.yml  template, reads env vars, no secrets
├── .github/workflows/      nightly dbt build
├── dashboard/  ml/  app/  experiments/  genai/
└── docs/
    ├── setup_gcp.md        how to set up BigQuery + credentials
    ├── metrics.md          one definition per metric
    ├── lessons/            week-by-week lessons and exercises
    └── ba/                 requirements, process map, memo
```

## Lessons

Each week has a beginner-friendly lesson with commands to run and exercises:
[docs/lessons/](docs/lessons/).

## Getting started

Full steps, including the free BigQuery sandbox and the GitHub secret for the nightly run,
are in **[docs/setup_gcp.md](docs/setup_gcp.md)**. Short version:

```bash
pip install -r requirements.txt
gcloud auth application-default login
export GCP_PROJECT_ID=your-project-id
cp dbt/profiles.example.yml ~/.dbt/profiles.yml
cd dbt && dbt build
```

## Credentials

No credentials are stored in this repo. Local runs use your own Google login; the nightly
run reads a service-account key from a GitHub Actions secret. `.gitignore` blocks key files
and `profiles.yml`.

## License

MIT
