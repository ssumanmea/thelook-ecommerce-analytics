-- Reconciliation test: total revenue must be the same whether you add up
-- orders or add up order items. If these differ, a join is dropping or
-- duplicating rows somewhere. Returns a row only when they disagree.
with by_order as (
    select sum(net_revenue) as total from {{ ref('fct_orders') }}
),
by_item as (
    select sum(net_revenue) as total from {{ ref('fct_order_items') }}
)
select by_order.total as order_total, by_item.total as item_total
from by_order cross join by_item
where abs(by_order.total - by_item.total) > 0.01
