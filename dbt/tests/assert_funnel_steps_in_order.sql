-- A session that reached "purchase" should also have reached "cart".
-- Set to warn: it's a data finding worth knowing, not a pipeline break.
{{ config(severity='warn') }}
select session_id
from {{ ref('fct_sessions') }}
where reached_purchase and not reached_cart
