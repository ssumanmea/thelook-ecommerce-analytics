-- Monthly cohort retention: of customers whose first valid order was in month M,
-- what share ordered again N months later? Cohorts from the last 24 complete months.
with valid as (
    select user_id, date_trunc(order_date, month) as order_month
    from `{marts}.fct_orders`
    where is_valid_order
      and order_date < date_trunc(current_date(), month)
),
cohort as (
    select user_id, min(order_month) as cohort_month
    from valid
    group by user_id
),
activity as (
    select distinct
        cohort.cohort_month,
        date_diff(valid.order_month, cohort.cohort_month, month) as months_since_first,
        valid.user_id
    from valid
    join cohort using (user_id)
),
sizes as (
    select cohort_month, count(*) as cohort_size from cohort group by cohort_month
)
select
    activity.cohort_month,
    sizes.cohort_size,
    activity.months_since_first,
    count(*)                                                as active_customers,
    round(count(*) / sizes.cohort_size, 4)                  as retention_rate
from activity
join sizes using (cohort_month)
where activity.cohort_month >= date_sub(date_trunc(current_date(), month), interval 24 month)
group by 1, 2, 3
order by 1, 3
