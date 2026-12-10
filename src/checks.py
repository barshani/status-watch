import sys
import duckdb

CHECKS = {
    "duplicate incidents in fct_incident": """
        select count(*) - count(distinct (vendor_key, incident_id))
        from fct_incident
    """,
    "negative durations": """
        select count(*) from fct_incident where hours_to_resolve < 0
    """,
    "bridge rows without an incident": """
        select count(*)
        from bridge_incident_component b
        left join fct_incident f
          on f.vendor_key = b.vendor_key and f.incident_id = b.incident_id
        where f.incident_id is null
    """,
    "incidents with more than one current status": """
        select count(*)
        from (
        select vendor, incident_id
        from incident_status_history
        where is_current
        group by vendor, incident_id
        having count(*) > 1
    )
    """,
    "dim_component duplicates on (vendor, component_id)": """
            select count(*)
            from (
                select vendor, component_id
                from dim_component
                group by vendor,component_id
                having count(*) > 1
            )
    """,
    "newest snapshot older than 2 days": """
        select count(*)
        from (select max(snapshot_date) as newest from stg_incident_snapshots)
        where newest < current_date - 2
    """,
        
}


def main():
    con = duckdb.connect("warehouse.duckdb", read_only=True)
    failed = False
    for name, sql in CHECKS.items():
        bad = con.execute(sql).fetchone()[0]
        status = "OK  " if bad == 0 else "FAIL"
        print(f"{status} {name}: {bad}")
        if bad != 0:
            failed = True
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()