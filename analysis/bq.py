"""Small helper: run a SQL file from analysis/sql against your dbt marts in BigQuery."""
import os
from pathlib import Path

from google.cloud import bigquery

ROOT = Path(__file__).resolve().parents[1]


def marts_dataset() -> str:
    project = os.environ["GCP_PROJECT_ID"]
    prefix = os.environ.get("DBT_BQ_DATASET", "dbt_prod")
    return f"{project}.{prefix}_marts"


def client() -> bigquery.Client:
    return bigquery.Client(project=os.environ["GCP_PROJECT_ID"], location="US")


def run_sql(sql: str, params=None):
    job_config = bigquery.QueryJobConfig(query_parameters=params or [])
    return client().query(sql.format(marts=marts_dataset()), job_config=job_config).to_dataframe()


def run_file(name: str, params=None):
    return run_sql((ROOT / "analysis" / "sql" / f"{name}.sql").read_text(), params)
