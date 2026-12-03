-- dim_customers must keep every user (the left join must not drop or duplicate anyone).
-- Note: BigQuery doesn't allow WHERE without FROM, so the counts are CTEs.
with users as (
    select count(*) as n from {{ ref('stg_thelook__users') }}
),
customers as (
    select count(*) as n from {{ ref('dim_customers') }}
)
select users.n as users, customers.n as customers
from users cross join customers
where users.n != customers.n
