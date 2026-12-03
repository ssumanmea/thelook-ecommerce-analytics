"""Checks that the evaluator's result comparison is neither too strict nor too lenient.

Uses the 30 real gold answers (genai/gold_answers.json):
  * every gold answer must match itself, even with renamed columns and shuffled rows;
  * deliberately wrong answers (changed values, missing or extra rows) must NOT match.

Run:  python genai/test_compare.py
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import results_match  # noqa: E402

gold = json.loads((Path(__file__).resolve().parent / "gold_answers.json").read_text())
checks = passed = 0


def check(name, condition):
    global checks, passed
    checks += 1
    passed += bool(condition)
    if not condition:
        print("FAIL:", name)


for qid, g in gold.items():
    df = pd.DataFrame(g["rows"], columns=g["columns"])
    # 1. identical answer, renamed columns, reversed row order -> must match
    renamed = df.copy()
    renamed.columns = [f"col_{i}" for i in range(df.shape[1])]
    check(f"{qid} matches itself", results_match(df, renamed.iloc[::-1]))

    # 2. a wrong number -> must not match
    numeric = [c for c in df.columns if pd.to_numeric(df[c], errors="coerce").notna().all()]
    if numeric:
        wrong = df.copy()
        c = numeric[0]
        wrong[c] = pd.to_numeric(wrong[c]) * 1.05 + 1
        check(f"{qid} rejects a changed value", not results_match(df, wrong))
    # 3. a missing or extra row -> must not match
    if len(df) > 1:
        check(f"{qid} rejects a missing row", not results_match(df, df.iloc[1:]))
    else:
        check(f"{qid} rejects an extra row", not results_match(df, pd.concat([df, df])))
    # 4. a wrong label -> must not match
    text = [c for c in df.columns if c not in numeric]
    if text:
        wrong = df.copy()
        wrong[text[0]] = "something else"
        check(f"{qid} rejects a wrong label", not results_match(df, wrong))

print(f"{passed}/{checks} comparison checks passed across {len(gold)} gold answers")
sys.exit(0 if passed == checks else 1)
