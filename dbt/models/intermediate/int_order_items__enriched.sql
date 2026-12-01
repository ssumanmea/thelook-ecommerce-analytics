-- Grain: one row per order item.
-- Adds product cost and category to each line, and works out revenue and margin.
-- "Intermediate" = a reusable building block. Dashboards don't read it directly.

with order_items as (
    select * from {{ ref('stg_thelook__order_items') }}
),

products as (
    select * from {{ ref('stg_thelook__products') }}
),

joined as (
    select
        order_items.order_item_id,
        order_items.order_id,
        order_items.user_id,
        order_items.product_id,
        order_items.item_status,
        order_items.ordered_at,
        order_items.shipped_at,
        order_items.delivered_at,
        order_items.returned_at,

        products.category,
        products.department,
        products.brand,

        order_items.sale_price,
        products.unit_cost,
        products.retail_price,

        -- An item only counts as revenue if it wasn't cancelled or returned.
        -- This rule is written down in docs/metrics.md.
        order_items.item_status not in ('cancelled', 'returned') as is_revenue_item

    from order_items
    left join products
        on order_items.product_id = products.product_id
),

final as (
    select
        *,
        if(is_revenue_item, sale_price, 0)                       as net_revenue,
        if(is_revenue_item, unit_cost, 0)                        as net_cost,
        if(is_revenue_item, sale_price - unit_cost, 0)           as gross_margin,
        safe_divide(retail_price - sale_price, retail_price)     as discount_rate
    from joined
)

select * from final
