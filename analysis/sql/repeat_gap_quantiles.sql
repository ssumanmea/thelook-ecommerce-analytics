-- Median and quartiles of days between consecutive valid orders.
with valid as (
    select
        order_date,
        lag(order_date) over (partition by user_id order by ordered_at, order_id) as prev_date
    from `{marts}.fct_orders`
    where is_valid_order
)
select
    count(*)                                                        as repeat_orders,
    approx_quantiles(date_diff(order_date, prev_date, day), 4)      as quartiles_days
from valid
where prev_date is not null
