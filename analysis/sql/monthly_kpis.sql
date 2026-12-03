-- One row per month: orders, customers, revenue, margin, average order value.
-- Only complete months (the current month is still in progress).
select
    date_trunc(order_date, month)                                as month,
    countif(is_valid_order)                                      as valid_orders,
    count(distinct if(is_valid_order, user_id, null))            as ordering_customers,
    countif(is_valid_order and is_first_order)                   as first_orders,
    round(sum(gross_merchandise_value), 2)                       as gmv,
    round(sum(net_revenue), 2)                                   as net_revenue,
    round(sum(gross_margin), 2)                                  as gross_margin,
    round(safe_divide(sum(gross_margin), sum(net_revenue)), 4)   as gross_margin_pct,
    round(safe_divide(sum(net_revenue), countif(is_valid_order)), 2) as net_revenue_per_order,
    round(safe_divide(countif(order_status = 'returned'), countif(is_valid_order)), 4) as order_return_rate,
    round(safe_divide(countif(order_status = 'cancelled'), count(*)), 4) as order_cancel_rate
from `{marts}.fct_orders`
where order_date < date_trunc(current_date(), month)
group by month
order by month
