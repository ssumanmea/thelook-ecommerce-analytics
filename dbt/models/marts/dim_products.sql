-- DIMENSION table. Grain: one row per product.
-- Descriptive attributes you filter and group by (category, brand, price band).

select
    product_id,
    product_name,
    brand,
    category,
    department,
    sku,
    distribution_center_id,
    unit_cost,
    retail_price,
    list_margin,
    safe_divide(list_margin, retail_price)  as list_margin_pct,
    case
        when retail_price < 25  then '1. under $25'
        when retail_price < 50  then '2. $25-50'
        when retail_price < 100 then '3. $50-100'
        else                         '4. $100+'
    end                                     as price_band
from {{ ref('stg_thelook__products') }}
