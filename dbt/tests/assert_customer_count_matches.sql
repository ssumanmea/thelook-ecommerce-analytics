-- dim_customers must keep every user (the left join must not drop or duplicate anyone).
select
    (select count(*) from {{ ref('stg_thelook__users') }}) as users,
    (select count(*) from {{ ref('dim_customers') }})      as customers
where (select count(*) from {{ ref('stg_thelook__users') }})
   != (select count(*) from {{ ref('dim_customers') }})
