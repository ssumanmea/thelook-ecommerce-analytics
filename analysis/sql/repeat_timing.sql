-- How long until a customer's next valid order? Gaps between consecutive valid orders.
with valid as (
    select
        user_id, order_date,
        lag(order_date) over (partition by user_id order by ordered_at, order_id) as prev_date
    from `{marts}.fct_orders`
    where is_valid_order
),
gaps as (
    select date_diff(order_date, prev_date, day) as gap_days
    from valid
    where prev_date is not null
)
select
    case
        when gap_days <= 30  then '0-30'
        when gap_days <= 60  then '31-60'
        when gap_days <= 90  then '61-90'
        when gap_days <= 180 then '91-180'
        when gap_days <= 365 then '181-365'
        else '365+'
    end                                                as gap_bucket,
    min(gap_days)                                      as bucket_min_days,
    count(*)                                           as repeat_orders
from gaps
group by gap_bucket
order by bucket_min_days
