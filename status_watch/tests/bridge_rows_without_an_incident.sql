select b.*
        from {{ ref('bridge_incident_component') }} b
        left join {{ ref('fct_incident') }} f
          on f.vendor_key = b.vendor_key and f.incident_id = b.incident_id
        where f.incident_id is null