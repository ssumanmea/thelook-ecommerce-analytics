-- Size and date range of each mart. Used for the README's "data at a glance".
select 'fct_orders' as table_name, count(*) as row_count,
       min(order_date) as min_date, max(order_date) as max_date
from `{marts}.fct_orders`
union all
select 'fct_order_items', count(*), min(order_date), max(order_date) from `{marts}.fct_order_items`
union all
select 'fct_sessions', count(*), min(session_date), max(session_date) from `{marts}.fct_sessions`
union all
select 'dim_customers', count(*), min(signup_date), max(signup_date) from `{marts}.dim_customers`
union all
select 'dim_products', count(*), null, null from `{marts}.dim_products`
