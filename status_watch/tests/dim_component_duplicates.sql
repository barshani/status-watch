select vendor, component_id
from {{ ref('dim_component') }}
group by vendor,component_id
having count(*) > 1