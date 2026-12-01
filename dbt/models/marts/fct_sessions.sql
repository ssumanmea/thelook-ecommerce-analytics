-- FACT table. Grain: one row per website session.
-- Use this for funnel conversion (sessions -> product view -> cart -> purchase).

select
    session_id,
    user_id,
    user_id is not null      as is_known_user,
    session_started_at,
    session_ended_at,
    session_date,
    session_duration_seconds,
    event_count,
    traffic_source,
    browser,
    reached_product,
    reached_cart,
    reached_purchase
from {{ ref('int_sessions__aggregated') }}
