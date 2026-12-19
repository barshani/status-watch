with impacts as (
    select distinct impact from {{ref('stg_incidents')}}
)
select
    impact,
    case 
    when impact = 'none' then 0
    when impact = 'maintenance' then 1
    when impact = 'minor' then 2
    when impact = 'major' then 3
    when impact = 'critical' then 4
    end as severity_order,
    row_number() over (order by severity_order) as impact_key
from impacts
