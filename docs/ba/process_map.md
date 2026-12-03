# Process map: monthly performance reporting

## Current state (before)

```mermaid
flowchart TD
    A[Analyst exports orders CSV from admin tool] --> B[Copies into Excel]
    B --> C[Manually removes cancelled / returned rows<br/>rules differ by person]
    C --> D[Builds pivot tables]
    D --> E[Pastes charts into slides]
    E --> F{VP questions a number?}
    F -- yes --> G[Analyst re-pulls data and reconciles by hand]
    G --> D
    F -- no --> H[Report sent, about 1 week after month end]
```

**Pain points:** manual steps at every stage; inconsistent definitions; no tests, so errors
are found by the VP; no customer-level view, so no targeting; slow.

## Future state (after, built in this repo)

```mermaid
flowchart TD
    A[(Raw tables in BigQuery)] --> B[dbt staging: clean + rename]
    B --> C[dbt marts: orders, items, sessions,<br/>customers, products]
    C --> T{65+ automated data tests pass?}
    T -- no --> X[Run fails, alert in GitHub Actions<br/>bad data never reaches the dashboard]
    T -- yes --> D[Analysis queries + charts]
    D --> E[Dashboard, refreshed nightly]
    C --> M[Repeat-purchase model scores]
    M --> R[CRM target list]
    E --> V[VP reads dashboard + monthly memo]
```

**Scheduler:** GitHub Actions, nightly. **Definitions:** `docs/metrics.md`.

## What changed

| Step | Before | After |
|---|---|---|
| Data pull | Manual export | Automatic, nightly |
| Business rules | In each person's spreadsheet | One dbt model per rule |
| Quality checks | VP spots errors | Automated tests stop bad runs |
| Customer targeting | None | Ranked 90-day buy probability |
| Campaign evaluation | Before/after comparison | Randomized test with power and CI |
