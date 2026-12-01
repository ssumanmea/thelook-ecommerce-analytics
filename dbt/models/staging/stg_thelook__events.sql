-- One row per website event. Used later for funnel conversion
-- (home -> department -> product -> cart -> purchase). IP address is dropped.
with source as (
    select * from {{ source('thelook', 'events') }}
),

renamed as (
    select
        id                                as event_id,
        user_id,                          -- null for anonymous visitors
        session_id,
        sequence_number,
        lower(event_type)                 as event_type,
        uri                               as page_uri,
        lower(browser)                    as browser,
        lower(traffic_source)             as traffic_source,
        city,
        state,
        postal_code,
        created_at                        as event_at,
        date(created_at)                  as event_date
    from source
)

select * from renamed
