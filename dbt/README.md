# dbt project

- `models/staging/`: one view per raw table, renamed and typed, PII columns dropped.
  Tests live in `_thelook__staging.yml`; sources in `_thelook__sources.yml`.
- `models/intermediate/`, `models/marts/`: coming in week 2.
- `tests/`: singular tests (each query returns the rows that break a rule).

Run from this folder: `dbt build` (models + tests), `dbt docs generate && dbt docs serve` (lineage site).
