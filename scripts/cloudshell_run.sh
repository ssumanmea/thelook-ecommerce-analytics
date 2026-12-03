#!/usr/bin/env bash
# One-shot run of every BigQuery step, designed for Google Cloud Shell
# (already logged in as you, nothing to install by hand).
#
#   git clone https://github.com/ssumanmea/thelook-ecommerce-analytics
#   cd thelook-ecommerce-analytics
#   bash scripts/cloudshell_run.sh YOUR_PROJECT_ID
#
# Outputs land in results/, data/ml/ and genai/gold_answers.json.
set -uo pipefail

export GCP_PROJECT_ID="${1:-$(gcloud config get-value project 2>/dev/null)}"
export DBT_BQ_DATASET="${DBT_BQ_DATASET:-dbt_prod}"
echo "Project: $GCP_PROJECT_ID   datasets: ${DBT_BQ_DATASET}_*"
gcloud config set project "$GCP_PROJECT_ID" >/dev/null 2>&1

python3 -m venv ~/.venv-thelook
source ~/.venv-thelook/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt -r requirements-analysis.txt

mkdir -p ~/.dbt results
cp dbt/profiles.example.yml ~/.dbt/profiles.yml

echo "== 1/4 dbt build (models + tests) =="
( cd dbt && dbt build 2>&1 | tee ../results/dbt_build_log.txt )
cp dbt/target/run_results.json results/dbt_run_results.json 2>/dev/null || true

echo "== 2/4 analysis queries =="
python analysis/run_analysis.py

echo "== 3/4 ML feature snapshots =="
python ml/build_features.py

echo "== 4/4 text-to-SQL gold answers =="
python genai/run_gold.py

echo "ALL DONE"
