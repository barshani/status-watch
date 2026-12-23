select *
from (select max(snapshot_date) as newest from stg_incident_snapshots)
where newest < current_date - 2