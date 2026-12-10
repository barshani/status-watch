import logging
from pathlib import Path

import duckdb

log = logging.getLogger("status-watch")

# Order matters: a model can only use tables built before it.
MODELS = [
    "stg_incident_snapshots",
    "stg_incidents",
    "stg_incident_update_snapshots",
    "stg_incident_updates",
    "stg_incident_components",
    "dim_vendor",
    "dim_impact",
    "dim_date",
    "dim_component",
    "fct_incident",
    "bridge_incident_component",
    "incident_status_history",
]

def build(db_path="warehouse.duckdb", models_dir="models"):
    con = duckdb.connect(db_path)
    for name in MODELS:
        sql = (Path(models_dir) / f"{name}.sql").read_text()
        con.execute(f"create or replace table {name} as {sql}")
        rows = con.execute(f"select count(*) from {name}").fetchone()[0]
        log.info("built %s: %d rows", name, rows)
    con.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    build()