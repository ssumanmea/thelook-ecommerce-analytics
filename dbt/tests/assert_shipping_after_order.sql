-- An order can't ship before it was placed, or be delivered before it shipped.
select order_id, ordered_at, shipped_at, delivered_at
from {{ ref('stg_thelook__orders') }}
where shipped_at < ordered_at
   or delivered_at < shipped_at
