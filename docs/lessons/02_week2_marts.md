# Lesson 2: Facts, dimensions and marts

**Goal of this lesson:** understand how raw-ish staging tables become the tables a
dashboard and a model actually use, and be able to explain every design choice.

**Before you start:** Lesson 1 done, and `dbt build` working on your BigQuery project.
Pull the latest code first: `git checkout main && git pull`.

**Time:** about 2 to 3 hours.

---

## 1. What week 2 added

```
staging                     intermediate                     marts
───────                     ────────────                     ─────
stg_order_items ─┐
                 ├─► int_order_items__enriched ─┬─► fct_order_items
stg_products ────┘                              ├─► fct_orders ─► dim_customers
stg_orders ─────────────────────────────────────┘                    ▲
stg_users ───────────────────────────────────────────────────────────┘
stg_products ─────────────────────────────────────► dim_products
stg_events ─────► int_sessions__aggregated ──────► fct_sessions
```

Seven new models, 26 new tests (65 in total), and [docs/metrics.md](../metrics.md), which defines
every metric in one place.

## 2. The concepts

### Grain: the most important word in data modelling

The **grain** of a table is what one row represents. "One row per order." "One row per
order item." "One row per customer per month." Every model file in this project starts
with a comment stating its grain.

Why it matters: if you join a one-row-per-order table to a one-row-per-item table and
then `sum(order_total)`, an order with 3 items gets counted 3 times. Most wrong numbers
in real companies come from mixing grains. Always ask "what is one row?" first.

### Fact tables vs. dimension tables

This is called a **star schema**, and it's what nearly every BI team uses.

| | Fact table (`fct_`) | Dimension table (`dim_`) |
|---|---|---|
| Represents | Events that happened | Things that exist |
| Examples here | orders, order items, sessions | customers, products |
| Mostly holds | numbers you add up (revenue, margin, counts) | descriptions you filter and group by (age band, category) |
| Grows | fast (every new order) | slowly |

A dashboard question like "net revenue by product category by month" is: take the
**fact** (`fct_order_items`), group by a **dimension** attribute (`category`) and a date.

### Intermediate models

Building blocks that more than one mart needs. `int_order_items__enriched` joins items to
products and calculates revenue and margin **once**. Both `fct_order_items` and
`fct_orders` read from it, so the margin rule can never drift between them.

### Business rules belong in one place

Is a returned item revenue? Is a cancelled order an order? There's no universal answer,
so the project picks one, writes it in [docs/metrics.md](../metrics.md), and codes it in
exactly one model. In interviews, "I defined metrics in one place so the dashboard and
the model agree" is a strong sentence. Read metrics.md now, including "Known judgment
calls."

## 3. Walk through the SQL

Open each file as you read. You know SQL from your parking-tickets project; here's
what's new.

**`int_order_items__enriched.sql`**
- `left join products`: keep every order item even if its product were missing. A
  `not_null` test on `unit_cost` then tells us if that ever happens. (Inner join would
  silently drop the row and the revenue with it.)
- `is_revenue_item`: a true/false column. Then `if(is_revenue_item, sale_price, 0)` is
  BigQuery's short way of writing `case when ... then ... else 0 end`.
- `safe_divide(a, b)`: returns null instead of crashing when `b` is 0.

**`fct_orders.sql`**
- `item_totals` CTE: changes the grain from item to order with `group by order_id`
  **before** joining. This is how you avoid the double-counting problem above.
- `row_number() over (partition by user_id order by ordered_at)`: a **window function**.
  For each customer separately, number their orders 1, 2, 3 in time order. You used
  these in PostgreSQL; BigQuery's syntax is the same.
- `lag(ordered_at) over (...)`: the previous order's date for the same customer. That
  gives `days_since_previous_order`, which is exactly the kind of feature the week 4
  repeat-purchase model will use.

**`int_sessions__aggregated.sql`**
- Rolls many click events into one row per session.
- `logical_or(event_type = 'cart')`: "was this true for *any* event in the session?"
  That's how each funnel flag is built.
- `array_agg(traffic_source ignore nulls order by sequence_number limit 1)[safe_offset(0)]`:
  "the traffic source of the session's first event." Long, but a common BigQuery pattern.

**`dim_customers.sql`**
- Starts from **all users** and left-joins order history, so customers who never bought
  stay in with 0 orders. Leaving them out would make conversion rates look better than
  they are.
- `countif(is_valid_order)`: count rows where the condition is true.

## 4. The tests, and why each exists

Open `dbt/models/marts/_marts.yml` and the `dbt/tests/` folder.

- **`unique` on every primary key.** The single most useful test. If a join ever fans
  out, this fails.
- **`relationships` from facts to dimensions.** Every order's `user_id` must exist in
  `dim_customers`.
- **`assert_order_revenue_reconciles.sql`.** Total net revenue from `fct_orders` must
  equal the total from `fct_order_items`. This is a **reconciliation test**, the same
  idea as the KPI validation you did at your Power BI internship, now automated.
- **`assert_customer_count_matches.sql`.** `dim_customers` must have exactly as many rows
  as users.
- **`assert_funnel_steps_in_order.sql`** (warn). A session that purchased should have
  had a cart event. If it warns, that's a finding about the data, worth noting.

## 5. Do it yourself

```bash
git checkout main && git pull
cd dbt
dbt build                         # builds and tests everything, in dependency order
dbt build --select +fct_orders    # fct_orders and everything upstream of it
dbt build --select dim_customers+ # dim_customers and everything downstream
```

Record the results:
- [ ] Number of models and tests, and how many PASS / WARN / ERROR.
- [ ] Did `assert_funnel_steps_in_order` warn? If yes, how many sessions?

Then answer these in the BigQuery console (replace `YOUR_PROJECT_ID`). Write the
answers down in your own notes; they're your first real findings.

```sql
-- a) Net revenue and gross margin % by year
select
  extract(year from order_date)                as year,
  round(sum(net_revenue), 0)                   as net_revenue,
  round(sum(gross_margin) / sum(net_revenue), 3) as gross_margin_pct
from `YOUR_PROJECT_ID.dbt_dev_marts.fct_orders`
group by year
order by year;

-- b) What share of customers who ordered became repeat customers?
select
  countif(is_repeat_customer) / countif(lifetime_orders >= 1) as repeat_rate
from `YOUR_PROJECT_ID.dbt_dev_marts.dim_customers`;

-- c) Funnel: share of sessions reaching each step
select
  count(*)                    as sessions,
  avg(cast(reached_product as int64))  as to_product,
  avg(cast(reached_cart as int64))     as to_cart,
  avg(cast(reached_purchase as int64)) as to_purchase
from `YOUR_PROJECT_ID.dbt_dev_marts.fct_sessions`;
```

Notice that query (a) computes margin % as `sum / sum`, not `avg(margin_pct)`. Averaging
percentages gives every order equal weight regardless of size, which is wrong.

**What you can't check until BigQuery is set up:** everything in this section. The code
was checked for syntax and dry-run on a handful of made-up rows, but it has never run on
the real theLook data. If a test fails on your first run, that's normal and useful: read
the message, and bring it to the next session.

## 6. Exercises

1. **Add a dimension attribute.** In `dim_customers.sql`, add a column
   `days_to_first_order` = days between `signup_date` and `first_order_at`
   (hint: `date_diff(date(first_order_at), signup_date, day)`). Rebuild with
   `dbt build --select dim_customers`. What's the median? (`approx_quantiles(x, 2)[offset(1)]`)
2. **Make the reconciliation test fail on purpose.** In `fct_orders.sql`, change the
   `left join item_totals` to an `inner join` and also filter `where orders.order_status != 'cancelled'`
   at the end. Run `dbt build --select +fct_orders+`. Which tests fail and why? Undo it.
   This is how you learn what each test protects.
3. **Change a business rule.** Suppose the VP says returned items should still count as
   revenue for now. Make that change in **one** place, update `docs/metrics.md` to match,
   rebuild, and compare query (a) before and after. How much did revenue change? Then
   decide which rule you'd keep and write one sentence explaining why in metrics.md.

Commit your changes on a branch, push, and open a pull request to merge them.

## 7. What you can say after this lesson

> "I modelled the e-commerce data as a star schema in dbt: order, order-item and session
> fact tables plus customer and product dimensions, with metric definitions kept in one
> place and reconciliation tests that check revenue matches at both grains."

Add numbers (model count, test count, row counts) only from your own run.
