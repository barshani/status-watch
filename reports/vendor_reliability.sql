select d.vendor_name ,count(f.incident_id) as incident_count ,round(median(f.hours_to_resolve), 1) as median_time
from fct_incident f
join dim_vendor d on f.vendor_key = d.vendor_key
group by d.vendor_name
order by incident_count desc 