-- One row per order. Light renaming and casting only; no business logic here.
with source as (
    select * from {{ source('thelook', 'orders') }}
),

renamed as (
    select
        order_id,
        user_id,
        lower(status)                     as order_status,
        gender                            as customer_gender,
        num_of_item                       as item_count,
        created_at                        as ordered_at,
        shipped_at,
        delivered_at,
        returned_at,
        date(created_at)                  as order_date
    from source
)

select * from renamed
