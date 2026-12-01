-- Flags products whose unit cost exceeds list price (negative list margin).
-- Set to warn: worth knowing about, but it's a data finding, not a pipeline break.
{{ config(severity='warn') }}
select product_id, unit_cost, retail_price
from {{ ref('stg_thelook__products') }}
where unit_cost > retail_price
