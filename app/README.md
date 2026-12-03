# Streamlit app

Three tabs, all reading from files committed in this repo (no cloud login needed):

- **Dashboard:** monthly KPIs, revenue trend with hover detail, funnel by traffic source,
  category revenue vs. margin, cohort retention heatmap.
- **Repeat-purchase model:** model metrics, a what-if scorer for individual customers,
  the highest-scoring customers, and buy rate by score decile.
- **A/B test:** lift and confidence intervals for each email vs. control.

```bash
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

Versions in `app/requirements.txt` are pinned to the ones the model was trained with.
