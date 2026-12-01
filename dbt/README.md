# dbt project

- `models/staging/`: one view per raw table, renamed and typed, PII columns dropped.
  Tests live in `_thelook__staging.yml`; sources in `_thelook__sources.yml`.
- `models/intermediate/`: reusable building blocks (enriched order items, sessions).
- `models/marts/`: star schema used downstream: `fct_orders`, `fct_order_items`, `fct_sessions`, `dim_customers`, `dim_products`. Metric rules: `../docs/metrics.md`.
- `tests/`: singular tests (each query returns the rows that break a rule).

Run from this folder: `dbt build` (models + tests), `dbt docs generate && dbt docs serve` (lineage site).
