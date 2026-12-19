with update_counts as (
    select vendor, incident_id, count(*) as update_count
    from {{ref('stg_incident_updates')}}
    group by vendor, incident_id
)
select
    i.incident_id,
    v.vendor_key,
    i.name,
    i.status,
    cd.date_key as created_date_key,
    rd.date_key as resolved_date_key,
    im.impact_key,
    case when i.resolved_at >= coalesce(i.started_at, i.created_at)
        then epoch(i.resolved_at - coalesce(i.started_at, i.created_at)) / 3600.0
    end as hours_to_resolve,
    coalesce(u.update_count, 0) as update_count
from {{ref('stg_incidents')}} i
join {{ref('dim_vendor')}} v on v.vendor_name = i.vendor
left join {{ref('dim_date')}} cd on cd.date = coalesce(i.started_at, i.created_at)::date
left join {{ref('dim_date')}} rd on rd.date = i.resolved_at::date
left join {{ref('dim_impact')}} im on im.impact = i.impact
left join update_counts u
    on u.vendor = i.vendor and u.incident_id = i.incident_id