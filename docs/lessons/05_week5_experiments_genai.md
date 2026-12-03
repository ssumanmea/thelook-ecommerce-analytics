# Lesson 5: A/B testing and an evaluated AI text-to-SQL step

**Goal:** read and run a real experiment end to end, and learn how to test an AI feature
honestly instead of demoing it.

**Files:** `experiments/ab_analysis.py`, [experiments/README.md](../../experiments/README.md),
`genai/questions.py`, `genai/evaluate.py`, [genai/README.md](../../genai/README.md).

---

## Part A: A/B testing

### 1. Why randomize?

If you email your best customers and they buy more, you can't tell whether the email
worked or they were always going to buy. **Random assignment** makes the groups alike in
everything except the email, so any difference afterwards is caused by the email.

### 2. The checklist, in the order you do it

1. **Write the plan first.** Metric, comparison, significance level. Deciding after you see
   the data is how people fool themselves.
2. **Sample-ratio mismatch (SRM).** If you planned 1/3 each and got 40/30/30, something broke
   in the assignment. Chi-square test; here p = 0.90, fine.
3. **Balance.** Pre-treatment averages should match across groups. They do.
4. **Power / minimum detectable effect (MDE).** With this many customers, what's the
   smallest lift we could reliably see? Here: 0.25 percentage points at 80% power.
   If the true effect is smaller, "not significant" doesn't mean "no effect".
5. **The test.** Two-proportion z-test for conversion, with a confidence interval for the
   difference. Report the interval, not just the p-value: it tells you how big the effect
   plausibly is.
6. **Skewed metrics.** Spend is mostly $0 with a few big orders, so the script also uses a
   **bootstrap** interval: resample customers thousands of times and see how the
   difference varies.
7. **Multiple comparisons.** Two email arms → split α = 5% into 2.5% each (Bonferroni).
   Thirty segment cuts → Holm correction. Test enough segments and something will look
   significant by chance.
8. **Decision**, with caveats.

### 3. Do it yourself

```bash
pip install -r requirements-analysis.txt
python experiments/ab_analysis.py
```

### 4. Exercises

1. Change `ALPHA_FAMILY` to 0.10. Does any decision change? Why is changing α after
   seeing results bad practice?
2. Using `statsmodels`' `NormalIndPower`, how many customers per group would you need to
   detect a 0.1 pp lift at 80% power? Is that realistic?
3. Write the "next test" plan in 5 lines: hypothesis, audience, metric, sample size, duration.

---

## Part B: AI text-to-SQL, measured

### 1. What it does

`genai/evaluate.py` gives Claude the schema in `genai/schema.md` and one plain-English
question at a time ("Which category has the highest return rate?"). Claude returns SQL; the
script runs it on BigQuery and compares the result with the **gold answer** from SQL you
can read in `genai/questions.py`.

### 2. Why an evaluation matters more than a demo

Anyone can show one impressive question. Employers who say "use AI to analyze data" want
to know: **how often is it right, and how does it fail?** The 30 questions go from simple
counts to joins and metric definitions (gross margin %, repeat customer), which is
exactly where AI tools make subtle mistakes like averaging percentages.

### 3. How results are compared

`genai/compare.py` ignores column names and row order, rounds numbers to 2 decimals, and
checks that both sides return the same rows. This is called **execution accuracy**.

### 4. Run it (needs an Anthropic API key)

```bash
pip install anthropic
ant auth login            # or: export ANTHROPIC_API_KEY=...
python genai/evaluate.py  # about 30 small requests, a few cents
```

Then open `genai/eval_results.csv`, read every failure, and group them: wrong table,
wrong metric definition, wrong filter, SQL error. Write that table into `genai/README.md`.

### 5. Exercises

1. Add 5 harder questions of your own to `questions.py`, with gold SQL.
2. Remove the "Metric rules" section from `schema.md` and rerun. Does accuracy drop on
   q14 to q18? That tells you how much written definitions help an AI tool.

## What you can say

> "I analysed a real 64,000-customer email experiment: pre-registered metrics, SRM and
> balance checks, power analysis, z-tests with Bonferroni and Holm corrections, and a
> ship decision. I also built a text-to-SQL evaluation with 30 hand-answered questions to
> measure where an LLM gets business SQL wrong."
