with files as (
    select filename, unnest(incidents) as i
    from read_json('../raw/*/*.json', filename = true, union_by_name = true)
)
select
    split_part(filename, '/', 3)                              as vendor,
    regexp_extract(filename, '(\d{4}-\d{2}-\d{2})', 1)::date  as snapshot_date,
    i.id                                                      as incident_id,
    i.name                                                    as name,
    i.status                                                  as status,
    i.impact                                                  as impact,
    i.created_at::timestamp                                   as created_at,
    i.updated_at::timestamp                                   as updated_at,
    i.resolved_at::timestamp                                  as resolved_at,
    i.started_at::timestamp                                   as started_at
from files