select v.vendor_name, c.component_name, count(distinct b.incident_id) as num_incidents
from bridge_incident_component b
join dim_vendor v on b.vendor_key = v.vendor_key
join dim_component c on b.component_key = c.component_key
group by v.vendor_name, c.component_name
order by num_incidents desc
limit 10