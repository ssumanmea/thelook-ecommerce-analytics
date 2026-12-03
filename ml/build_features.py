"""Build two point-in-time snapshots from BigQuery and save them for training.

  train snapshot: cutoff = first day of this month - 180 days  (label window ends 90 days ago)
  test  snapshot: cutoff = first day of this month -  90 days  (label window ends at month start)

Training on the older snapshot and testing on the newer one mimics real use:
you fit on the past and are judged on what happens next.
"""
import datetime as dt
import json
import sys
from pathlib import Path

from google.cloud import bigquery

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from bq import ROOT, run_sql  # noqa: E402

OUT = ROOT / "data" / "ml"
OUT.mkdir(parents=True, exist_ok=True)

anchor = dt.date.today().replace(day=1)
cutoffs = {"train": anchor - dt.timedelta(days=180), "test": anchor - dt.timedelta(days=90)}
sql = (ROOT / "ml" / "sql" / "customer_features.sql").read_text()

for split, cutoff in cutoffs.items():
    df = run_sql(sql, [bigquery.ScalarQueryParameter("cutoff", "DATE", cutoff)])
    df["snapshot_date"] = df["snapshot_date"].astype(str)  # plain type: no BigQuery libs needed to read
    df.to_parquet(OUT / f"features_{split}.parquet", index=False)
    print(f"{split}: cutoff {cutoff}, {len(df):,} customers, "
          f"positive rate {df['bought_next_90d'].mean():.3%}")

(OUT / "snapshots.json").write_text(json.dumps({k: str(v) for k, v in cutoffs.items()}, indent=2))
