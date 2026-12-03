-- Do slower deliveries get returned more often? Delivered orders only.
select
    case
        when days_to_deliver < 2 then '1. <2 days'
        when days_to_deliver < 4 then '2. 2-4 days'
        when days_to_deliver < 6 then '3. 4-6 days'
        else '4. 6+ days'
    end                                                     as delivery_speed,
    count(*)                                                as delivered_orders,
    round(avg(cast(order_status = 'returned' as int64)), 4) as return_rate
from `{marts}.fct_orders`
where delivered_at is not null
group by delivery_speed
order by delivery_speed
