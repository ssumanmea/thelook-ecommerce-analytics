"""Run the 30 gold queries and save the answers to genai/gold_answers.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bq import ROOT, run_sql  # noqa: E402
from questions import QUESTIONS  # noqa: E402

answers = {}
for qid, question, sql in QUESTIONS:
    df = run_sql(sql)
    answers[qid] = {"question": question, "columns": list(df.columns),
                    "rows": json.loads(df.to_json(orient="values", date_format="iso"))}
    print(qid, answers[qid]["rows"][:3])

(ROOT / "genai" / "gold_answers.json").write_text(json.dumps(answers, indent=2))
