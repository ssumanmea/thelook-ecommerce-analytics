# "Ask your data": text-to-SQL with a measured evaluation

**Status:** harness and answer key complete; LLM scoring not yet run (needs an Anthropic API key).

## What's here

| File | What it does |
|---|---|
| `questions.py` | 30 business questions with hand-written gold SQL, from simple counts to joins and metric definitions |
| `gold_answers.json` | Gold answers from running that SQL on the real marts (3 Dec 2026) |
| `schema.md` | The only context the model gets: table/column descriptions and metric rules |
| `evaluate.py` | Asks Claude for SQL per question, runs it on BigQuery, compares with gold |
| `compare.py` | Result comparison (ignores column names and row order, 2-decimal tolerance) |

## How to run the evaluation

From Cloud Shell (which already has BigQuery access):

```bash
cd ~/thelook-ecommerce-analytics && git pull
source ~/.venv-thelook/bin/activate
pip install anthropic
ant auth login          # or: export ANTHROPIC_API_KEY=...
export GCP_PROJECT_ID=thelook-analytics-516422 DBT_BQ_DATASET=dbt_prod
python genai/evaluate.py
```

It makes 30 small requests (a few cents). Output: `genai/eval_results.csv` and an accuracy line.

## Results

_Fill this in from your own run: accuracy (N/30), then a table of failures grouped by
cause (wrong table, wrong metric definition, wrong filter, SQL error), with one example each._

## Why measure it

A demo shows one good answer. An evaluation shows how often it's right and how it fails,
which is what you need before letting anyone rely on it. Questions q14–q18 test metric
definitions (e.g. margin % as a ratio of sums), where AI tools commonly make subtle mistakes.
