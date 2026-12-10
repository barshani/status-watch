# Star schema

```mermaid
erDiagram
    dim_vendor ||--o{ fct_incident : vendor_key
    dim_impact ||--o{ fct_incident : impact_key
    dim_date ||--o{ fct_incident : created_date_key
    dim_date ||--o{ fct_incident : resolved_date_key

    fct_incident {
        string incident_id
        int vendor_key
        int created_date_key
        int resolved_date_key
        int impact_key
        string name
        string status
        float hours_to_resolve
        int update_count
    }
    dim_vendor {
        int vendor_key
        string vendor_name
    }
    dim_date {
        int date_key
        date date
        int year
        int month
        string weekday
    }
    dim_impact {
        int impact_key
        string impact
    }
        dim_component {
        int component_key PK
        string vendor
        string component_id
        string component_name
    }
    bridge_incident_component {
        int vendor_key FK
        string incident_id
        int component_key FK
    }
    incident_status_history {
        string vendor
        string incident_id
        string status
        timestamp valid_from
        timestamp valid_to
        boolean is_current
    }

    fct_incident ||--o{ bridge_incident_component : "vendor_key + incident_id"
    dim_component ||--o{ bridge_incident_component : "component_key"
    fct_incident ||--o{ incident_status_history : "vendor + incident_id"
```

Grain: - `fct_incident`: one row per incident at one vendor, latest version.
       - `bridge_incident_component`: one row per incident and component affected.
       - `incident_status_history`: one row per status period of an incident (SCD Type 2: `valid_from`, `valid_to`).