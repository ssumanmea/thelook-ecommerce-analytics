-- Point-in-time features for the 90-day repeat-purchase model.
--
-- @cutoff is the "today" of the snapshot. Features use ONLY data from before
-- @cutoff; the label uses ONLY the 90 days from @cutoff. That separation is what
-- prevents leakage (using the future to predict the future).
--
-- Population: customers with at least one valid order before @cutoff.

with orders_before as (
    select *
    from `{marts}.fct_orders`
    where is_valid_order and order_date < @cutoff
),

items_before as (
    select *
    from `{marts}.fct_order_items`
    where order_date < @cutoff and item_status != 'cancelled'
),

order_feats as (
    select
        user_id,
        count(*)                                                    as frequency,
        sum(net_revenue)                                            as monetary,
        avg(net_revenue)                                            as avg_order_value,
        date_diff(@cutoff, max(order_date), day)                    as recency_days,
        date_diff(@cutoff, min(order_date), day)                    as days_since_first_order,
        countif(order_date >= date_sub(@cutoff, interval 90 day))   as orders_last_90d,
        sum(if(order_date >= date_sub(@cutoff, interval 90 day), net_revenue, 0)) as revenue_last_90d,
        avg(item_count)                                             as avg_items_per_order,
        countif(order_status = 'returned') / count(*)               as order_return_rate
    from orders_before
    group by user_id
),

item_feats as (
    select
        user_id,
        count(distinct category)                                    as distinct_categories,
        avg(discount_rate)                                          as avg_discount_rate,
        avg(if(department = 'Women', 1, 0))                         as share_womens_items
    from items_before
    group by user_id
),

session_feats as (
    select
        user_id,
        countif(session_date >= date_sub(@cutoff, interval 30 day)) as sessions_last_30d,
        countif(session_date >= date_sub(@cutoff, interval 90 day)) as sessions_last_90d,
        countif(session_date >= date_sub(@cutoff, interval 90 day) and reached_cart) as cart_sessions_last_90d
    from `{marts}.fct_sessions`
    where user_id is not null and session_date < @cutoff
    group by user_id
),

labels as (
    select distinct user_id, 1 as bought_next_90d
    from `{marts}.fct_orders`
    where is_valid_order
      and order_date >= @cutoff
      and order_date <  date_add(@cutoff, interval 90 day)
)

select
    @cutoff                                                         as snapshot_date,
    c.user_id,
    c.age,
    c.gender,
    c.country,
    c.acquisition_channel,
    date_diff(@cutoff, c.signup_date, day)                          as tenure_days,
    o.frequency,
    o.monetary,
    o.avg_order_value,
    o.recency_days,
    o.days_since_first_order,
    o.orders_last_90d,
    o.revenue_last_90d,
    o.avg_items_per_order,
    o.order_return_rate,
    i.distinct_categories,
    i.avg_discount_rate,
    i.share_womens_items,
    coalesce(s.sessions_last_30d, 0)                                as sessions_last_30d,
    coalesce(s.sessions_last_90d, 0)                                as sessions_last_90d,
    coalesce(s.cart_sessions_last_90d, 0)                           as cart_sessions_last_90d,
    coalesce(l.bought_next_90d, 0)                                  as bought_next_90d
from order_feats o
join `{marts}.dim_customers` c using (user_id)
left join item_feats i using (user_id)
left join session_feats s using (user_id)
left join labels l using (user_id)
