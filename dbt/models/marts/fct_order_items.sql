-- FACT table. Grain: one row per order item.
-- Use this for product, category and brand analysis (what sells, what earns margin).

select
    order_item_id,
    order_id,
    user_id,
    product_id,
    item_status,
    category,
    department,
    brand,
    ordered_at,
    date(ordered_at)        as order_date,
    sale_price,
    unit_cost,
    retail_price,
    discount_rate,
    is_revenue_item,
    net_revenue,
    net_cost,
    gross_margin
from {{ ref('int_order_items__enriched') }}
