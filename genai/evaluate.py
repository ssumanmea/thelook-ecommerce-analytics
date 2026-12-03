"""Text-to-SQL evaluation: ask Claude to write SQL for each question, run it,
and compare the result with the gold answer.

Needs BigQuery access (as for the analysis) and Anthropic API credentials:
    ant auth login            # or: export ANTHROPIC_API_KEY=...
    python genai/evaluate.py

Writes genai/eval_results.csv (one row per question) and prints the accuracy.
"""
import re
import sys
import time
from pathlib import Path

import anthropic
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bq import ROOT, marts_dataset, run_sql  # noqa: E402
from compare import results_match  # noqa: E402
from questions import QUESTIONS  # noqa: E402

MODEL = "claude-opus-5-5"
SCHEMA = (ROOT / "genai" / "schema.md").read_text().replace("{marts}", marts_dataset())
SYSTEM = (
    "You translate business questions into one BigQuery Standard SQL query.\n"
    "Return only the SQL inside a single ```sql code block, with no explanation.\n\n" + SCHEMA
)

client = anthropic.Anthropic()


def generate_sql(question: str) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        output_config={"effort": "low"},
        system=SYSTEM,
        messages=[{"role": "user", "content": question}],
    )
    if response.stop_reason == "refusal":
        return ""
    text = "".join(b.text for b in response.content if b.type == "text")
    m = re.search(r"```sql\s*(.*?)```", text, re.S | re.I)
    return (m.group(1) if m else text).strip().rstrip(";")


rows = []
for qid, question, gold_sql in QUESTIONS:
    t0 = time.time()
    sql = generate_sql(question)
    gold = run_sql(gold_sql)
    try:
        pred = run_sql(sql.replace("{", "{{").replace("}", "}}"))
        ok, error = results_match(gold, pred), ""
    except Exception as exc:  # the query failed to run
        ok, error = False, str(exc).splitlines()[0][:200]
    rows.append({"qid": qid, "question": question, "correct": ok, "error": error,
                 "generated_sql": sql, "seconds": round(time.time() - t0, 1)})
    print(f"{qid} {'PASS' if ok else 'FAIL'} {error}")

out = pd.DataFrame(rows)
out.to_csv(ROOT / "genai" / "eval_results.csv", index=False)
print(f"\nExecution accuracy: {out['correct'].sum()}/{len(out)} = {out['correct'].mean():.0%}")
