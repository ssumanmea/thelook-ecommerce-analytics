-- Customer value by acquisition channel (all customers who signed up before this month).
select
    acquisition_channel,
    count(*)                                                            as customers,
    round(avg(cast(lifetime_orders >= 1 as int64)), 4)                  as pct_ordered,
    round(safe_divide(countif(is_repeat_customer), countif(lifetime_orders >= 1)), 4) as repeat_rate_of_buyers,
    round(safe_divide(sum(lifetime_net_revenue), countif(lifetime_orders >= 1)), 2)   as net_revenue_per_buyer,
    round(safe_divide(sum(lifetime_gross_margin), countif(lifetime_orders >= 1)), 2) as gross_margin_per_buyer
from `{marts}.dim_customers`
where signup_date < date_trunc(current_date(), month)
group by acquisition_channel
order by customers desc
