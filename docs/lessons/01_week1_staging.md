# Lesson 1: The warehouse, dbt and staging models

**Goal of this lesson:** understand what week 1 built, get it running on your own Google
Cloud project, and make one change yourself.

**Time:** about 2 hours, including setup.

---

## 1. The big picture in one paragraph

A company's raw data (orders, customers, website clicks) lands in a **data warehouse**,
a database built for analysis on large tables. Analysts don't query the raw tables
directly for reporting, because raw data is messy and everyone would clean it slightly
differently. Instead, a **pipeline** turns raw tables into clean, tested, well-named
tables that everyone shares. **dbt** is the most common tool for writing that pipeline
in SQL. That's what this project builds.

```
raw tables  →  staging (clean)  →  intermediate (combine)  →  marts (ready to use)
 (Google's)       week 1                 week 2                    week 2
```

## 2. The pieces, in plain words

**BigQuery.** Google's cloud data warehouse. You write SQL in a browser and it runs on
Google's machines, so a query over millions of rows takes seconds on a laptop. Other
companies use Snowflake, Databricks or Azure Synapse; the ideas transfer directly.

**The sandbox.** A free BigQuery mode with no credit card. Two limits matter: tables
expire after 60 days, and you can't run `INSERT`/`UPDATE`/`MERGE` statements. Neither
blocks this project.

**theLook.** A public dataset Google hosts in BigQuery: a fake online clothing store
with about 100k customers, orders, products and website events. It's **synthetic**, so
always say so when you present results.

**dbt (data build tool).** You write each table as a `SELECT` statement in a `.sql`
file. dbt works out the order to build them in, creates them in BigQuery, and runs
tests on them. Two pieces of dbt syntax you'll see everywhere:

- `{{ source('thelook', 'orders') }}` points at a **raw** table that dbt doesn't build.
  Sources are declared in `dbt/models/staging/_thelook__sources.yml`.
- `{{ ref('stg_thelook__orders') }}` points at **another dbt model**. Using `ref` is how
  dbt learns the dependency order (it draws this as a "lineage graph").

**Staging model.** One per raw table, and only light work: rename columns to clear names
(`id` → `order_id`), fix types, lower-case text, drop columns you shouldn't carry
(we drop names, emails and street addresses). No joins, no business rules. Open
`dbt/models/staging/stg_thelook__orders.sql` and read it now. It's 25 lines.

**View vs. table.** A *view* is a saved query: it stores nothing and re-runs when you
read it. A *table* stores the result. Staging models are views (cheap, always fresh);
marts are tables (fast for dashboards). This is set in `dbt/dbt_project.yml` under
`+materialized`.

**Data tests.** Assertions about the data that dbt checks on every run:

| Test | Means | Catches |
|---|---|---|
| `unique` | no duplicate values | a bad join that doubled rows |
| `not_null` | no blanks | missing keys |
| `relationships` | every value exists in another table | an order pointing at a customer who doesn't exist |
| `accepted_values` | only these values allowed | a new, unexpected order status |
| singular test (a `.sql` file in `dbt/tests/`) | the query must return zero rows | any custom rule, e.g. "shipped before ordered" |

Tests marked `severity: warn` print a warning but don't stop the run.

**GitHub Actions.** GitHub can run commands for you on a schedule. The file
`.github/workflows/dbt_nightly.yml` runs `dbt build` every night, so if the data ever
breaks a test, you find out. That's "orchestration" on a job posting.

## 3. Do it yourself

Follow **[docs/setup_gcp.md](../setup_gcp.md)** sections 1 and 2. When `dbt build` finishes,
you should see every model and test listed with `PASS` or `WARN`. Write down:

- [ ] How many models were built? How many tests passed, warned, failed?
- [ ] Which tests (if any) gave `WARN`? Open that test and explain to yourself why.

Then look at what dbt made. In the BigQuery console, find the `dbt_dev_staging` dataset in
the left panel and open `stg_thelook__orders`. Views have no Preview tab, so query it:

```sql
select order_status, count(*) as orders
from `YOUR_PROJECT_ID.dbt_dev_staging.stg_thelook__orders`
group by order_status
order by orders desc;
```

Finally, see the lineage graph:

```bash
cd dbt
dbt docs generate
dbt docs serve      # opens a website; click the blue circle bottom-right for the graph
```

## 4. Git in five commands

You'll use these every day from now on.

```bash
git pull                     # get the latest version from GitHub
git checkout -b my-change    # start a branch for your change
git status                   # see what you changed
git add -A && git commit -m "Describe the change"
git push -u origin my-change # send it to GitHub, then open a pull request there
```

## 5. Exercises

1. **Add a column.** In `stg_thelook__orders.sql`, add
   `extract(dayofweek from created_at) as order_day_of_week`. Run
   `dbt build --select stg_thelook__orders` (the `--select` flag builds just one model).
   Query it: which day of the week has the most orders?
2. **Break a test on purpose.** In `_thelook__staging.yml`, remove `'returned'` from the
   accepted order statuses. Run `dbt build --select stg_thelook__orders`. Read the failure
   message: it tells you which value broke the rule and how many rows. Put it back.
3. **Write a singular test.** Create `dbt/tests/assert_user_age_is_reasonable.sql` that
   returns customers whose `age` is below 12 or above 100 from `stg_thelook__users`. Does
   it pass?

Commit your exercise 1 and 3 changes on a branch and push them. That's your first real
contribution to the repo.

## 6. What you can say in an interview after this lesson

> "I set up a dbt project on BigQuery with staging models over the raw e-commerce tables,
> and data tests for keys, relationships and allowed values, running nightly on GitHub
> Actions."

Only say it once you've run it and done the exercises.
