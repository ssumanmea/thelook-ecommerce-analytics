# 90-day repeat-purchase model

**Question:** for a customer who has bought at least once, will they place another valid
order in the next 90 days?

| File | Purpose |
|---|---|
| `sql/customer_features.sql` | Point-in-time features: only data before the snapshot date; label from the 90 days after |
| `build_features.py` | Builds a train snapshot (cutoff 180 days back) and a later test snapshot (90 days back) from BigQuery |
| `train.py` | Trains logistic regression (baseline) and gradient boosting; evaluates out-of-time; saves model, metrics, charts |
| `model.joblib` | The chosen model (gradient boosting) |

## Results (test snapshot 2 Sep 2026, 62,525 customers, 7.1% bought)

| Model | ROC AUC | PR AUC | Buy rate in top 10% | Lift |
|---|---|---|---|---|
| Logistic regression | 0.725 | 0.197 | 24.2% | 3.4x |
| **Gradient boosting** | **0.738** | **0.212** | **25.0%** | **3.5x** |

The top 20% of scores contain 51% of next-quarter buyers. Probabilities are well calibrated.
Account tenure is by far the strongest feature, a pattern that partly reflects how the
synthetic data is generated (see `reports/analysis.md`).

![Model evaluation](../reports/figures/ml_evaluation.png)
