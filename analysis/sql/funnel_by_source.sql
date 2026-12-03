-- Funnel conversion by traffic source, complete months only, last 12 months.
with s as (
    select *
    from `{marts}.fct_sessions`
    where session_date <  date_trunc(current_date(), month)
      and session_date >= date_sub(date_trunc(current_date(), month), interval 12 month)
)
select
    coalesce(traffic_source, 'unknown')                         as traffic_source,
    count(*)                                                    as sessions,
    round(avg(cast(reached_product  as int64)), 4)              as pct_product,
    round(avg(cast(reached_cart     as int64)), 4)              as pct_cart,
    round(avg(cast(reached_purchase as int64)), 4)              as pct_purchase,
    round(safe_divide(countif(reached_purchase), countif(reached_cart)), 4) as cart_to_purchase
from s
group by traffic_source
union all
select 'ALL', count(*),
    round(avg(cast(reached_product  as int64)), 4),
    round(avg(cast(reached_cart     as int64)), 4),
    round(avg(cast(reached_purchase as int64)), 4),
    round(safe_divide(countif(reached_purchase), countif(reached_cart)), 4)
from s
order by sessions desc
