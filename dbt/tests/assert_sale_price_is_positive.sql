-- Singular test: returns rows that break the rule. Zero rows = pass.
select order_item_id, sale_price
from {{ ref('stg_thelook__order_items') }}
where sale_price <= 0
