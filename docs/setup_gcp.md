# Setting up BigQuery (free) and running dbt

Everything here is free: the BigQuery **sandbox** needs no credit card, and
querying the public theLook dataset fits easily inside the free 1 TB/month of
query processing. **Never commit a key file or paste one into chat.**

## 1. Create a Google Cloud project (BigQuery sandbox)

1. Go to <https://console.cloud.google.com/bigquery> and sign in with a personal Google account.
2. When prompted, create a new project, e.g. `thelook-analytics`. Note the **Project ID**
   (it may get a number suffix, like `thelook-analytics-123456`).
3. You'll see a "Sandbox" banner. That's fine. Sandbox limits that matter here:
   - Tables expire after 60 days. The nightly run rebuilds them, so this doesn't matter.
   - No DML (`INSERT/UPDATE/MERGE`). That's why marts are `table`, not `incremental`.
4. Sanity check: in the BigQuery console, run
   ```sql
   select count(*) from `bigquery-public-data.thelook_ecommerce.orders`;
   ```

## 2. Run dbt locally

```bash
# From the repo root
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Install the gcloud CLI first: https://cloud.google.com/sdk/docs/install
gcloud auth application-default login   # opens a browser, uses your own Google login

export GCP_PROJECT_ID=your-project-id   # Windows PowerShell: $env:GCP_PROJECT_ID="your-project-id"
export DBT_BQ_DATASET=dbt_dev

mkdir -p ~/.dbt
cp dbt/profiles.example.yml ~/.dbt/profiles.yml   # lives OUTSIDE the repo

cd dbt
dbt debug     # should end with "All checks passed!"
dbt build     # creates the views and runs every test
```

Your models land in datasets named `dbt_dev_staging`, `dbt_dev_marts`, and so on,
all in the **US** location (required, because theLook is stored in the US).

## 3. Nightly run on GitHub Actions

The workflow in `.github/workflows/dbt_nightly.yml` skips itself until these exist.

1. **Create a service account** in the Cloud console:
   IAM & Admin → Service Accounts → Create. Name it `dbt-ci`.
   Grant it two roles on your project: **BigQuery Data Editor** and **BigQuery Job User**.
2. Open the service account → Keys → Add key → JSON. A file downloads.
   Keep it somewhere outside this repo, and delete it once step 3 is done.
3. In your GitHub repo: Settings → Secrets and variables → Actions:
   - **Secrets** tab → New secret `GCP_SA_KEY` → paste the whole JSON file contents.
   - **Variables** tab → New variable `GCP_PROJECT_ID` → your project ID.
4. Actions tab → "dbt nightly build" → Run workflow. It should go green.
   After that it runs by itself every night and writes to `dbt_prod_*` datasets.

## If something breaks

| Symptom | Likely cause |
|---|---|
| `Dataset ... was not found in location EU` | Profile `location` must be `US`. |
| `Access Denied: ... bigquery.jobs.create` | Service account is missing **BigQuery Job User**. |
| `DML over table ... is not supported` in sandbox | A model is set to `incremental`; use `table`. |
| `env var required but not provided: GCP_PROJECT_ID` | Export it (step 2) or set the GitHub variable (step 3). |
