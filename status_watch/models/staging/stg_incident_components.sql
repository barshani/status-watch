with files as (
    select filename, unnest(incidents) as i
    from read_json('../raw/*/*.json', filename = true, union_by_name = true)
),
components as (
    select filename, i.id as incident_id, unnest(i.components) as c
    from files
)
select
    split_part(filename, '/', 3)                              as vendor,
    regexp_extract(filename, '(\d{4}-\d{2}-\d{2})', 1)::date  as snapshot_date,
    incident_id,
    c.id                                                      as component_id,
    c.name                                                    as component_name
from components