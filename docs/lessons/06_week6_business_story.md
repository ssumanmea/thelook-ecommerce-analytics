# Lesson 6: Requirements, process maps and the executive memo

**Goal:** practise the part of the job that most postings rank first: stakeholder
communication and storytelling. Turn the technical work into decisions.

**Files:** [docs/ba/requirements.md](../ba/requirements.md),
[docs/ba/process_map.md](../ba/process_map.md), [docs/ba/vp_memo.md](../ba/vp_memo.md).

---

## 1. Requirements: start from the decision, not the data

A good requirements doc answers, in order: what problem, for whom, which questions, what
"done" looks like (acceptance criteria), and what's out of scope. Notice in
`requirements.md` that every business question points to the file that answers it, and every
functional requirement has a test you could check. "Dashboard is user-friendly" isn't a
requirement; "every primary key is tested unique" is.

## 2. Process maps: before and after

Business analysts map the **current state** (with its pain points) and a **future state**.
`process_map.md` uses Mermaid diagrams, which GitHub draws automatically from text. Notice
the future state has a **decision diamond** for the tests: bad data stops the run instead of
reaching the VP. That one box is the whole argument for the pipeline.

## 3. The one-page memo

Structure used in `vp_memo.md` (the "pyramid principle"):
1. **The answer first.** Three recommendations, in one line each.
2. **Evidence**, one short paragraph per recommendation, with the number that matters.
3. **Caveats** a careful reader would raise, before they raise them.
4. **Asks / next steps**, with owners.

Rules: no jargon the VP wouldn't use ("AUC" becomes "the top 10% are X times more likely to
buy"); every number traceable to a file; say what the data can't tell you.

## 4. Exercises

1. Rewrite the memo's first paragraph for a different reader: the head of merchandising.
   What changes?
2. Add a "Non-goals" line to `requirements.md` for something a stakeholder might wrongly
   expect from v1.
3. Practise a 2-minute spoken walkthrough of the whole project (record yourself): problem →
   pipeline → one finding → model → experiment → what you'd do next.

## 5. Resume bullets (fill in from YOUR runs)

- Built a BigQuery + dbt pipeline (12 models, 65 data tests incl. revenue reconciliation),
  scheduled nightly with GitHub Actions; defined e-commerce metrics in a single source of truth.
- Modelled 90-day repeat purchase with out-of-time validation (AUC 0.738, top-decile lift 3.5x)
  and deployed a Streamlit app with dashboard, customer scoring and experiment views.
- Analysed a 64,000-customer randomized email test (power analysis, SRM check, Bonferroni/Holm):
  men's email lifted conversion from 0.57% to 1.25%; recommended rollout with follow-up test.
- Wrote requirements, before/after process maps and a one-page VP memo translating results
  into three actions.
