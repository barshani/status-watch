with ranked as (
                select *,
                       row_number() over (partition by vendor, component_id, component_name order by snapshot_date desc) as rnk
                from stg_incident_components
            ),
            latest as (
                select vendor, component_id, component_name
                from ranked
                where rnk = 1
            )
            select
                row_number() over (order by vendor, component_id) as component_key,
                vendor,
                component_id,
                component_name
            from latest