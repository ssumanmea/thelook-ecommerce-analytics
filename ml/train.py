"""Train and evaluate the 90-day repeat-purchase model.

Input : data/ml/features_train.parquet, data/ml/features_test.parquet (from build_features.py)
Output: ml/model.joblib, results/ml_metrics.json, results/ml_feature_importance.csv,
        results/ml_deciles.csv, reports/figures/ml_*.png, app/data/scored_customers.parquet

Two models are compared on the SAME later-in-time test snapshot:
  1. Logistic regression (simple, explainable baseline)
  2. Histogram gradient boosting (non-linear, handles interactions)
"""
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, roc_curve
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "ml"
RES = ROOT / "results"
FIG = ROOT / "reports" / "figures"
APP = ROOT / "app" / "data"
for p in (RES, FIG, APP):
    p.mkdir(parents=True, exist_ok=True)

TARGET = "bought_next_90d"
NUMERIC = ["age", "tenure_days", "frequency", "monetary", "avg_order_value", "recency_days",
           "days_since_first_order", "orders_last_90d", "revenue_last_90d", "avg_items_per_order",
           "order_return_rate", "distinct_categories", "avg_discount_rate", "share_womens_items",
           "sessions_last_30d", "sessions_last_90d", "cart_sessions_last_90d"]
CATEGORICAL = ["gender", "country_group", "acquisition_channel"]
SEED = 42

train = pd.read_parquet(DATA / "features_train.parquet")
test = pd.read_parquet(DATA / "features_test.parquet")

# Keep the 8 most common countries (learned from TRAIN only), group the rest as "Other".
top_countries = train["country"].value_counts().head(8).index
for df in (train, test):
    df["country_group"] = np.where(df["country"].isin(top_countries), df["country"], "Other")
    df[NUMERIC] = df[NUMERIC].astype(float).fillna(0)

X_train, y_train = train[NUMERIC + CATEGORICAL], train[TARGET].astype(int)
X_test, y_test = test[NUMERIC + CATEGORICAL], test[TARGET].astype(int)

onehot = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
models = {
    "logistic_regression": Pipeline([
        ("prep", ColumnTransformer([("num", StandardScaler(), NUMERIC), ("cat", onehot, CATEGORICAL)])),
        ("clf", LogisticRegression(max_iter=2000)),
    ]),
    "gradient_boosting": Pipeline([
        ("prep", ColumnTransformer([("num", "passthrough", NUMERIC), ("cat", onehot, CATEGORICAL)])),
        ("clf", HistGradientBoostingClassifier(learning_rate=0.05, max_iter=300, max_leaf_nodes=31,
                                               min_samples_leaf=100, l2_regularization=1.0,
                                               early_stopping=True, validation_fraction=0.15,
                                               random_state=SEED)),
    ]),
}

base_rate = y_test.mean()
metrics, scores = {}, {}
for name, model in models.items():
    model.fit(X_train, y_train)
    p = model.predict_proba(X_test)[:, 1]
    scores[name] = p
    top = np.argsort(-p)[: max(1, len(p) // 10)]
    metrics[name] = {
        "roc_auc": round(roc_auc_score(y_test, p), 4),
        "pr_auc": round(average_precision_score(y_test, p), 4),
        "brier": round(brier_score_loss(y_test, p), 4),
        "top_decile_precision": round(float(y_test.iloc[top].mean()), 4),
        "top_decile_lift": round(float(y_test.iloc[top].mean() / base_rate), 2),
    }
    print(name, metrics[name])

snap = json.loads((DATA / "snapshots.json").read_text())
summary = {
    "train_snapshot": snap["train"], "test_snapshot": snap["test"],
    "train_customers": int(len(train)), "test_customers": int(len(test)),
    "train_positive_rate": round(float(y_train.mean()), 4),
    "test_positive_rate": round(float(base_rate), 4),
    "models": metrics,
}
best = max(metrics, key=lambda k: metrics[k]["roc_auc"])
summary["chosen_model"] = best
(RES / "ml_metrics.json").write_text(json.dumps(summary, indent=2))
joblib.dump({"model": models[best], "numeric": NUMERIC, "categorical": CATEGORICAL,
             "top_countries": list(top_countries)}, ROOT / "ml" / "model.joblib")

# Decile table for the chosen model: how well does ranking concentrate buyers?
p = scores[best]
dec = pd.DataFrame({"p": p, "y": y_test.values})
dec["decile"] = pd.qcut(dec["p"].rank(method="first", ascending=False), 10, labels=range(1, 11))
deciles = dec.groupby("decile", observed=True).agg(customers=("y", "size"), avg_score=("p", "mean"),
                                                   buyers=("y", "sum"), buy_rate=("y", "mean")).reset_index()
deciles["share_of_all_buyers"] = deciles["buyers"] / deciles["buyers"].sum()
deciles["cum_share_of_buyers"] = deciles["share_of_all_buyers"].cumsum()
deciles.round(4).to_csv(RES / "ml_deciles.csv", index=False)

# Permutation importance on a sample of the test set (model-agnostic, uses raw columns)
sample = X_test.sample(min(len(X_test), 8000), random_state=SEED)
imp = permutation_importance(models[best], sample, y_test.loc[sample.index], scoring="roc_auc",
                             n_repeats=5, random_state=SEED)
importance = (pd.DataFrame({"feature": sample.columns, "auc_drop": imp.importances_mean,
                            "std": imp.importances_std})
              .sort_values("auc_drop", ascending=False))
importance.round(5).to_csv(RES / "ml_feature_importance.csv", index=False)

# Scored sample for the Streamlit app (no names/emails exist in these columns)
app_cols = ["user_id"] + NUMERIC + ["gender", "country", "acquisition_channel", TARGET]
scored = test[app_cols].copy()
scored["score"] = p
scored.sample(min(len(scored), 5000), random_state=SEED).to_parquet(APP / "scored_customers.parquet", index=False)

# ---------------- charts ----------------
BLUE, ORANGE, GREY, INK = "#257de0", "#f47230", "#9c9c9c", "#191919"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#cccccc", "xtick.color": "#666666", "ytick.color": "#666666"})

fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
ax = axes[0]
for (name, s), color in zip(scores.items(), [ORANGE, BLUE]):
    fpr, tpr, _ = roc_curve(y_test, s)
    ax.plot(fpr, tpr, color=color, lw=2, label=f"{name.replace('_', ' ')} (AUC {metrics[name]['roc_auc']:.3f})")
ax.plot([0, 1], [0, 1], color=GREY, lw=1, ls="--")
ax.set(xlabel="False positive rate", ylabel="True positive rate", title="ROC curve (test snapshot)")
ax.legend(frameon=False, fontsize=8, loc="lower right")

ax = axes[1]
ax.bar(deciles["decile"].astype(int), deciles["buy_rate"] * 100, color=BLUE, width=0.7)
ax.axhline(base_rate * 100, color=GREY, lw=1, ls="--")
ax.annotate(f"average {base_rate:.1%}", (10.4, base_rate * 100), va="bottom", ha="right", fontsize=8, color="#666666")
ax.set(xlabel="Score decile (1 = highest)", ylabel="% who bought in next 90 days", title="Buy rate by score decile")
ax.set_xticks(range(1, 11))

ax = axes[2]
frac_pos, mean_pred = calibration_curve(y_test, p, n_bins=10, strategy="quantile")
ax.plot([0, max(mean_pred.max(), frac_pos.max())], [0, max(mean_pred.max(), frac_pos.max())], color=GREY, lw=1, ls="--")
ax.plot(mean_pred, frac_pos, "o-", color=BLUE, lw=2, ms=6, mec="white", mew=1.5)
ax.set(xlabel="Predicted probability", ylabel="Observed buy rate", title=f"Calibration ({best.replace('_', ' ')})")
fig.tight_layout()
fig.savefig(FIG / "ml_evaluation.png", dpi=160)

fig, ax = plt.subplots(figsize=(7, 4.5))
top_imp = importance.head(10).iloc[::-1]
ax.barh(top_imp["feature"], top_imp["auc_drop"], color=BLUE, height=0.6)
ax.set(xlabel="Drop in AUC when the feature is shuffled", title="Top 10 features (permutation importance)")
fig.tight_layout()
fig.savefig(FIG / "ml_feature_importance.png", dpi=160)
print("chosen:", best)
