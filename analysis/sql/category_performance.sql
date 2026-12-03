-- Revenue, margin, discount and return rate by product category (last 12 complete months).
select
    category,
    countif(is_revenue_item)                                            as items_kept,
    round(sum(net_revenue), 2)                                          as net_revenue,
    round(sum(gross_margin), 2)                                         as gross_margin,
    round(safe_divide(sum(gross_margin), sum(net_revenue)), 4)          as gross_margin_pct,
    round(safe_divide(countif(item_status = 'returned'),
                      countif(item_status != 'cancelled')), 4)          as return_rate,
    round(avg(discount_rate), 4)                                        as avg_discount_rate
from `{marts}.fct_order_items`
where order_date <  date_trunc(current_date(), month)
  and order_date >= date_sub(date_trunc(current_date(), month), interval 12 month)
group by category
order by net_revenue desc
