"""Decide whether a generated query's result matches the gold result.

Column names and row order are ignored. Numbers are compared after rounding to
2 decimals (relative tolerance 0.1%). A result matches if both sides contain the
same multiset of rows, where each row is compared as a sorted tuple of values.
"""
import math
import re

import pandas as pd


def _norm(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "NULL"
    if hasattr(v, "isoformat"):
        return str(v)[:10]
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return round(float(v), 2)
    try:
        return round(float(v), 2)
    except (TypeError, ValueError):
        text = str(v).strip().lower()
        return text[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", text) else text  # dates vs. timestamps


def _rows(df: pd.DataFrame):
    rows = [tuple(sorted((_norm(v) for v in row), key=str)) for row in df.itertuples(index=False)]
    return sorted(rows, key=lambda r: tuple(str(x) for x in r))  # mixed types: sort as text


def _close(a, b):
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-3, abs_tol=0.011)
    return a == b


def results_match(gold: pd.DataFrame, pred: pd.DataFrame) -> bool:
    g, p = _rows(gold), _rows(pred)
    if len(g) != len(p):
        return False
    return all(len(rg) == len(rp) and all(_close(a, b) for a, b in zip(rg, rp)) for rg, rp in zip(g, p))
