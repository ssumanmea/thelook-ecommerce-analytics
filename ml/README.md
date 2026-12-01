# Repeat-purchase model (week 4)

Question: will a customer place another order in the next 90 days?
Plan: build features from dbt marts with a point-in-time cutoff (no leakage),
compare a logistic-regression baseline to a gradient-boosted model in scikit-learn,
and report AUC, precision/recall and a calibration check on a time-based holdout.
