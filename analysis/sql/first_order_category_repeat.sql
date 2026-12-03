-- Does what a customer buys first predict whether they come back?
-- Repeat rate by the department/category of the first valid order's largest item.
with first_orders as (
    select order_id, user_id
    from (
        select order_id, user_id,
               row_number() over (partition by user_id order by ordered_at, order_id) as n
        from `{marts}.fct_orders`
        where is_valid_order
    )
    where n = 1
),
first_item as (
    select
        oi.user_id, oi.department, oi.category,
        row_number() over (partition by oi.order_id order by oi.sale_price desc, oi.order_item_id) as rn
    from `{marts}.fct_order_items` oi
    join first_orders fo using (order_id)
)
select
    fi.department,
    fi.category,
    count(*)                                                            as customers,
    round(avg(cast(c.is_repeat_customer as int64)), 4)                  as repeat_rate
from first_item fi
join `{marts}.dim_customers` c using (user_id)
where fi.rn = 1
group by 1, 2
having count(*) >= 500
order by repeat_rate desc
