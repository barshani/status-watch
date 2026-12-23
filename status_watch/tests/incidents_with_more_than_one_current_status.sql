select vendor, incident_id
from {{ ref('incident_status_history') }}
where is_current
group by vendor, incident_id
having count(*) > 1