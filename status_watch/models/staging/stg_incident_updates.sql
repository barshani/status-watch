with ranked as (
    select *,
           row_number() over (partition by vendor , update_id order by snapshot_date desc) as row_num
    from {{ ref('stg_incident_update_snapshots') }}
)
select * exclude (row_num)
from ranked
where row_num = 1