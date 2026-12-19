select
    vendor,
    incident_id,
    status,
    created_at as valid_from,
    lead(created_at) over (
        partition by vendor, incident_id
        order by created_at , update_id
    ) as valid_to,
    valid_to is null as is_current
from {{ref('stg_incident_updates')}}