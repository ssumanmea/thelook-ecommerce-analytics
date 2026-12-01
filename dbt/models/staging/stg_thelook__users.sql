-- One row per customer. Names, email and street address are deliberately dropped:
-- analysis doesn't need them, and leaving PII out is good practice even on synthetic data.
with source as (
    select * from {{ source('thelook', 'users') }}
),

renamed as (
    select
        id                                as user_id,
        age,
        gender,
        city,
        state,
        country,
        postal_code,
        latitude,
        longitude,
        lower(traffic_source)             as acquisition_channel,
        created_at                        as signed_up_at,
        date(created_at)                  as signup_date
    from source
)

select * from renamed
