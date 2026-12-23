# status_watch (dbt project)

A dbt project that turns raw vendor status-page snapshots into a small star schema in DuckDB, with automated data tests. It runs in the daily GitHub Actions workflow, after the fetch step.

## How to run

From the repo root:

```
cd status_watch
dbt run
dbt test
```

dbt reads the raw JSON files from `../raw/*/*.json` and writes `dbt_warehouse.duckdb` in this folder (ignored by git). `profiles.yml` is included because DuckDB needs no credentials, so dbt must be run from inside this folder.

## Models

All models are materialized as tables.

| Layer | Models |
|---|---|
| Staging | `stg_incident_snapshots`, `stg_incidents`, `stg_incident_update_snapshots`, `stg_incident_updates`, `stg_incident_components` |
| Dimensions | `dim_vendor`, `dim_impact`, `dim_date`, `dim_component` |
| Facts | `fct_incident`, `bridge_incident_component`, `incident_status_history` |

**Grain of `fct_incident`:** one row per incident. `incident_id` is unique across all vendors.

## Tests (12)

- **Generic tests** in `models/marts/schema.yml`: `unique` and `not_null` on the keys of `fct_incident`, `dim_vendor` and `dim_component`, plus a `relationships` test from `fct_incident.vendor_key` to `dim_vendor`.
- **Singular tests** in `tests/`, each returning the rows that break a rule (an empty result means pass):
  - `negative_durations`: no incident has a negative resolution time
  - `bridge_rows_without_an_incident`: every bridge row has a matching incident
  - `incidents_with_more_than_one_current_status`: each incident has at most one current status
  - `dim_component_duplicates`: no duplicate components per vendor
  - `newest_snapshot_older_than_2_days`: fails when the newest snapshot is more than 2 days old

The freshness test fails locally whenever the raw data is old. In the daily workflow the fetch step runs first, so it passes.

## Notes

- The `unique` test on `incident_id` found that two vendor entries (Twilio and SendGrid) pointed to the same status page, so every shared incident appeared twice. The SendGrid entry was removed, leaving 17 vendors.
- The original pipeline (`src/build.py`, `src/checks.py`, `src/report.py`) still builds the live report from `warehouse.duckdb`. Moving the report to the dbt models is the next step.