-- Grain: one row per website session.
-- Rolls many click events up into one row, and records how far down the
-- shopping funnel the visitor got: product page -> cart -> purchase.

with events as (
    select * from {{ ref('stg_thelook__events') }}
),

sessions as (
    select
        session_id,

        -- A session can start anonymous and log in part-way, so take any known user_id.
        max(user_id)                                            as user_id,
        min(event_at)                                           as session_started_at,
        max(event_at)                                           as session_ended_at,
        count(*)                                                as event_count,

        -- The traffic source of the session's first event. "ignore nulls" because
        -- BigQuery arrays can't hold nulls; safe_offset returns null instead of erroring.
        array_agg(traffic_source ignore nulls order by sequence_number limit 1)[safe_offset(0)] as traffic_source,
        array_agg(browser ignore nulls order by sequence_number limit 1)[safe_offset(0)]        as browser,

        -- Funnel flags: did the session ever reach this step?
        logical_or(event_type = 'product')                     as reached_product,
        logical_or(event_type = 'cart')                        as reached_cart,
        logical_or(event_type = 'purchase')                    as reached_purchase
    from events
    group by session_id
)

select
    *,
    date(session_started_at)                                    as session_date,
    timestamp_diff(session_ended_at, session_started_at, second) as session_duration_seconds
from sessions
