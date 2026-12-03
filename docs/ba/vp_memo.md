# Memo: three moves for next quarter

**To:** VP of E-commerce · **From:** Analytics · **Date:** 3 December 2026
**Basis:** theLook data (synthetic) through November 2026, plus a real email A/B test (Hillstrom).
Supporting detail: [reports/analysis.md](../../reports/analysis.md).

## Recommendations

1. **Make second purchases the growth target, starting with new customers.** Only 34% of
   buyers ever come back, and newer customers are by far the most likely to.
2. **Use the repeat-purchase score to target the top 20% of customers each quarter.** That
   group contains half of next quarter's buyers.
3. **Roll out the men's-merchandise email as the default campaign**, and test a women's
   version on new customers next.

## Why

**Growth is coming from new orders, not loyalty.** Net revenue was $3.14M over the last 12
months, up 85%, with margin steady at 52%. But revenue per order slipped slightly
($76.63 → $75.48), and 54% of orders are someone's first. In the cohorts from a year ago,
only about 3–4% of new buyers ordered again in any later month.

**We can predict who comes back.** The repeat-purchase model, tested on a later period than
it was trained on, ranks customers well (AUC 0.74). The top 10% of scores buy at 25%,
3.5 times the 7.1% average; **the top 20% includes 51% of all next-quarter buyers**. The
strongest signal is how recently someone became a customer: accounts under 30 days old
reorder 50% of the time vs. 3% for those over four years old.

**Email works, and the version matters.** In a randomized test of 64,000 customers, the
men's-merchandise email raised two-week conversion from 0.57% to 1.25% and added about
**$770 in spend per 1,000 emails**. The women's version also worked (0.88%) but less, and
only clearly for new customers.

## Also worth knowing

- **A quarter of gross sales never becomes revenue**: about 15% of orders are cancelled and
  12% of the rest are returned. Understanding cancellations is likely the cheapest revenue win.
- **Jeans are the #2 category by revenue but earn 46% margin**, below the 52% average.
  Outerwear, Suits & Sport Coats and Accessories earn 56–60%.
- Acquisition channels and traffic sources perform almost identically here, so they aren't
  where the upside is in this data.

## Caveats

- theLook is synthetic; the growth curve and the strength of the tenure effect partly reflect
  how it's generated. The method transfers; the numbers would need re-running on real data.
- November's 60% jump over October is unexplained. Don't plan off it until it's checked.
- Email spend is revenue, not profit. Rollout should clear send cost plus product margin.

## Next steps

| Action | Owner | When |
|---|---|---|
| Export top-20% customer list from the app to CRM | Analytics + CRM | Next 2 weeks |
| Launch men's email to new-customer segment with a 10% holdout | CRM | Next month |
| Investigate cancellation reasons | Operations | This quarter |
