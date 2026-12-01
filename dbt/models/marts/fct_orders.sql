-- FACT table. Grain: one row per order.
-- Use this for revenue trends, order counts, and repeat-purchase behaviour.

with orders as (
    select * from {{ ref('stg_thelook__orders') }}
),

item_totals as (
    -- Roll the item lines up to one row per order.
    select
        order_id,
        count(*)                          as item_lines,
        sum(sale_price)                   as gross_merchandise_value,
        sum(net_revenue)                  as net_revenue,
        sum(net_cost)                     as net_cost,
        sum(gross_margin)                 as gross_margin
    from {{ ref('int_order_items__enriched') }}
    group by order_id
),

joined as (
    select
        orders.order_id,
        orders.user_id,
        orders.order_status,
        orders.ordered_at,
        orders.order_date,
        orders.shipped_at,
        orders.delivered_at,
        orders.returned_at,
        orders.item_count,

        coalesce(item_totals.item_lines, 0)               as item_lines,
        coalesce(item_totals.gross_merchandise_value, 0)  as gross_merchandise_value,
        coalesce(item_totals.net_revenue, 0)              as net_revenue,
        coalesce(item_totals.net_cost, 0)                 as net_cost,
        coalesce(item_totals.gross_margin, 0)             as gross_margin,

        orders.order_status != 'cancelled'                as is_valid_order,
        timestamp_diff(orders.delivered_at, orders.ordered_at, hour) / 24.0 as days_to_deliver
    from orders
    left join item_totals
        on orders.order_id = item_totals.order_id
),

sequenced as (
    -- Window functions: number each customer's orders 1, 2, 3... in time order,
    -- and look back at the previous order's date.
    select
        *,
        row_number() over (
            partition by user_id
            order by ordered_at, order_id
        )                                                  as customer_order_number,
        lag(ordered_at) over (
            partition by user_id
            order by ordered_at, order_id
        )                                                  as previous_order_at
    from joined
)

select
    *,
    customer_order_number = 1                              as is_first_order,
    timestamp_diff(ordered_at, previous_order_at, day)     as days_since_previous_order
from sequenced
