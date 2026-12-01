-- DIMENSION table. Grain: one row per customer.
-- Who the customer is, plus a summary of their order history.
-- Customers who never ordered are kept (with zero orders): they matter for conversion.

with users as (
    select * from {{ ref('stg_thelook__users') }}
),

order_history as (
    select
        user_id,
        countif(is_valid_order)                          as lifetime_orders,
        sum(net_revenue)                                 as lifetime_net_revenue,
        sum(gross_margin)                                as lifetime_gross_margin,
        min(if(is_valid_order, ordered_at, null))        as first_order_at,
        max(if(is_valid_order, ordered_at, null))        as last_order_at
    from {{ ref('fct_orders') }}
    group by user_id
)

select
    users.user_id,
    users.age,
    case
        when users.age < 25 then '1. under 25'
        when users.age < 35 then '2. 25-34'
        when users.age < 50 then '3. 35-49'
        else                     '4. 50+'
    end                                                  as age_band,
    users.gender,
    users.city,
    users.state,
    users.country,
    users.acquisition_channel,
    users.signed_up_at,
    users.signup_date,
    date_trunc(users.signup_date, month)                 as signup_month,

    coalesce(order_history.lifetime_orders, 0)           as lifetime_orders,
    coalesce(order_history.lifetime_net_revenue, 0)      as lifetime_net_revenue,
    coalesce(order_history.lifetime_gross_margin, 0)     as lifetime_gross_margin,
    order_history.first_order_at,
    order_history.last_order_at,
    date_trunc(date(order_history.first_order_at), month) as first_order_month,
    coalesce(order_history.lifetime_orders, 0) >= 2      as is_repeat_customer
from users
left join order_history
    on users.user_id = order_history.user_id
