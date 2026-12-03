# "Ask your data": a text-to-SQL evaluation harness

Before an AI assistant is allowed to answer business questions from the warehouse, it should
be measured. This module is the measuring stick: **30 business questions with hand-written,
hand-checked SQL answers** over the dbt marts, plus an evaluator that scores any model's SQL
by **execution accuracy** (does running it return the same result as the answer key?).

## What's here

| File | What it does |
|---|---|
| [`questions.py`](questions.py) | 30 questions with gold SQL, in five tiers: counts, filters and group-bys, metric definitions, time, multi-table joins |
| [`gold_answers.json`](gold_answers.json) | The answer key: results of the gold SQL on the BigQuery marts (3 Dec 2026) |
| [`schema.md`](schema.md) | The only context a model gets: table and column descriptions plus metric rules |
| [`compare.py`](compare.py) | Result comparison: ignores column names and row order, tolerates rounding, normalizes dates |
| [`test_compare.py`](test_compare.py) | 93 checks that the comparison accepts correct answers and rejects wrong ones |
| [`evaluate.py`](evaluate.py) | Generates SQL per question with an LLM, runs it on BigQuery, scores it, and writes `eval_results.csv` |
| [`run_gold.py`](run_gold.py) | Rebuilds the answer key from BigQuery |

## Design choices

- **Execution accuracy, not string matching.** Two different SQL queries can both be right,
  so results are compared, not query text.
- **Metric traps on purpose.** Questions q14–q18 need the documented metric rules
  (e.g. margin % is a ratio of sums, not an average of percentages; a repeat customer has
  2+ *valid* orders). These are where AI-written SQL most often goes subtly wrong.
- **The grader is tested too.** `test_compare.py` runs every gold answer against itself (with
  renamed columns and shuffled rows) and against deliberately broken versions (changed
  values, missing rows, wrong labels). Result: **93/93 checks pass**.

## Sample of the answer key

| ID | Question | Gold answer |
|---|---|---|
| q03 | What is total net revenue across all orders? | $8,116,680.08 |
| q19 | Which product category has the highest return rate? | Jumpsuits & Rompers |
| q20 | Which traffic source has the highest session-to-purchase conversion rate? | organic |
| q28 | List the top 3 brands by gross margin. | Calvin Klein, Carhartt, Diesel |
| q30 | In the Women department, which category had the most items kept? | Intimates |

## Running it

```bash
python genai/test_compare.py   # grader self-test, no cloud access needed
python genai/run_gold.py       # rebuild the answer key (BigQuery)
python genai/evaluate.py       # score an LLM (BigQuery + Anthropic API credentials)
```
