with pairs as (
    select distinct vendor, incident_id, component_id
    from {{ref('stg_incident_components')}}
)
select
    v.vendor_key,
    p.incident_id,
    c.component_key
from pairs p
join {{ref('dim_vendor')}} v on v.vendor_name = p.vendor
join {{ref('dim_component')}} c on c.vendor = p.vendor and c.component_id = p.component_id