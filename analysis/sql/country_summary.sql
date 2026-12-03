-- Customers and revenue by country.
select
    country,
    count(*)                                                as customers,
    countif(lifetime_orders >= 1)                           as buyers,
    round(sum(lifetime_net_revenue), 2)                     as net_revenue,
    round(safe_divide(countif(is_repeat_customer), countif(lifetime_orders >= 1)), 4) as repeat_rate_of_buyers
from `{marts}.dim_customers`
group by country
order by net_revenue desc
