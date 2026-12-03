# A/B test: does a promotional email lift purchases?

theLook has no real experiments, so this module analyses a **real, randomized experiment**
from an online retailer instead: Kevin Hillstrom's *MineThatData E-Mail Analytics and Data
Mining Challenge* (2008). It is a widely used public dataset for teaching experimentation.

- **Data:** [`data/ab_test/hillstrom.csv`](../data/ab_test/hillstrom.csv), 64,000 customers who
  bought in the past 12 months. Source: MineThatData (Kevin Hillstrom), March 2008; this copy
  is from a public GitHub mirror and matches the 64,000-row original.
- **Design:** customers were randomly split into three equal groups for a two-week campaign:
  a men's-merchandise email, a women's-merchandise email, or no email (control).
- **Code:** [`ab_analysis.py`](ab_analysis.py). Run with `python experiments/ab_analysis.py`.
  Every number below comes from that script's output in [`results/`](../results/).

## 1. Plan (written before looking at outcomes)

| | |
|---|---|
| Decision | Should we send this kind of email to customers like these? Which version? |
| Primary metric | Conversion rate (bought within 2 weeks), each email vs. no email |
| Secondary metrics | Visit rate; spend per customer (includes the many $0s) |
| Significance level | 5% overall, split across the 2 email-vs-control comparisons (Bonferroni): **2.5% each** |
| Sanity checks | Sample-ratio mismatch; pre-treatment balance between groups |
| Segments | Exploratory only, with Holm correction for the 30 segment tests |

## 2. Sanity checks: can we trust the randomization?

**Sample ratio.** 21,306 / 21,387 / 21,307 customers (33.3% / 33.4% / 33.3%).
Chi-square test p = 0.90, so there's no sign the split was broken.

**Balance.** Before the email, the groups look the same: average days since last purchase
5.75 / 5.77 / 5.77, average past-year spend $240.9 / $242.5 / $242.8, and 50% new customers
in each. ([`results/ab_balance.csv`](../results/ab_balance.csv))

## 3. Power: what could this test detect?

With 21,306 customers per group, a 0.57% baseline conversion rate and α = 2.5%, the test had
**80% power to detect an absolute lift of 0.25 percentage points** (a 43% relative lift), and
90% power for 0.29 pp. Smaller true effects could be missed. ([`results/ab_power.csv`](../results/ab_power.csv))

## 4. Results

![Lift by arm with confidence intervals](../reports/figures/ab_effects.png)

| Arm vs. no email | Conversion | Visit rate | Spend per customer |
|---|---|---|---|
| Control (no email) | 0.57% | 10.6% | $0.65 |
| **Men's email** | **1.25%** (+0.68 pp, 97.5% CI +0.47 to +0.89, p < 0.0001) | 18.3% (+7.7 pp) | $1.42 (+$0.77, CI +$0.44 to +$1.10) |
| Women's email | 0.88% (+0.31 pp, 97.5% CI +0.13 to +0.50, p = 0.0002) | 15.1% (+4.5 pp) | $1.08 (+$0.42, CI +$0.13 to +$0.71) |

Both emails beat no email on every metric, at the pre-set 2.5% level.
Head to head, the **men's email converted better than the women's**: 1.25% vs. 0.88%,
a difference of 0.37 pp (95% CI 0.17 to 0.56 pp, p = 0.0002). This comparison wasn't in
the primary plan, so treat it as strong supporting evidence, not the main test.

### Segments (exploratory)

After correcting for 30 tests, a few patterns hold up:
- The **men's email lifted conversion for both new and existing customers**, and across
  web, phone and multichannel shoppers.
- The **women's email only clearly worked for new customers** (+0.53 pp, Holm p < 0.001). For
  existing customers its lift was +0.09 pp and not distinguishable from zero.
- Lifts by past-spend bracket are noisy; most brackets are too small to say much.

These are leads for the next test, not conclusions. ([`results/ab_segments.csv`](../results/ab_segments.csv))

## 5. Decision

**Ship the men's email** to this customer base as the default campaign. It roughly doubled
conversion (0.57% → 1.25%) and added about **$0.77 of spend per customer emailed**, or about
**$770 per 1,000 emails** over two weeks.

**Caveats a stakeholder should hear:**
1. Spend is revenue, not profit. The email pays off if margin on $0.77 is more than the cost
   to send and any discount in the email. The dataset has no costs, so that check is left to
   the business.
2. The test ran two weeks. It doesn't show whether customers were pulled forward from later
   purchases, or whether repeated emails wear out.
3. **Next test:** women's email vs. men's email for *new* customers only, where the women's
   email showed its only clear lift.

## What this module shows

Pre-registration, sample-ratio and balance checks, power and minimum detectable effect,
two-proportion z-tests with confidence intervals, a bootstrap interval for a skewed metric,
multiple-testing correction, and a written ship / don't-ship decision.
