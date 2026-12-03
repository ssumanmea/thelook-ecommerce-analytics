"""Run every query in analysis/sql/ and save each result to results/<name>.csv.

Usage (from the repo root, after `dbt build`):
    export GCP_PROJECT_ID=your-project  DBT_BQ_DATASET=dbt_prod
    python analysis/run_analysis.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bq import ROOT, run_file  # noqa: E402

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

for sql_file in sorted((ROOT / "analysis" / "sql").glob("*.sql")):
    name = sql_file.stem
    df = run_file(name)
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name:32s} {len(df):>6,} rows -> results/{name}.csv")
