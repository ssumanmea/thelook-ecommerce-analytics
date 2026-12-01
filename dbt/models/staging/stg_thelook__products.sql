-- One row per product, with unit cost and list price for margin analysis.
with source as (
    select * from {{ source('thelook', 'products') }}
),

renamed as (
    select
        id                                as product_id,
        name                              as product_name,
        brand,
        category,
        department,
        sku,
        distribution_center_id,
        cast(cost as numeric)             as unit_cost,
        cast(retail_price as numeric)     as retail_price,
        cast(retail_price as numeric) - cast(cost as numeric) as list_margin
    from source
)

select * from renamed
