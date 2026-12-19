with files as (
    select filename, unnest(incidents) as i
    from read_json('../raw/*/*.json', filename = true, union_by_name = true)
),
updates as (
    select filename, unnest(i.incident_updates) as u
    from files
)
select
    split_part(filename, '/', 3) as vendor,
    regexp_extract(filename, '(\d{4}-\d{2}-\d{2})', 1)::date as snapshot_date,
    u.id as update_id,
    u.incident_id as incident_id,
    u.status as status,
    u.body as body,
    u.created_at::timestamp as created_at
from updates