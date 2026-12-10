# status-watch

status-watch collects incident data from the public status pages of 18 cloud
vendors every day. It keeps an untouched raw copy of each response, then
cleans it into tables in DuckDB. The pipeline is tested with pytest, runs on
a schedule with GitHub Actions, and can also run in Docker.
**Live report:** https://barshani.github.io/status-watch/

## How it works

1. **Fetch**: `src/fetch.py` reads the vendor list from `vendors.yaml`, calls each
   status API, and retries up to 3 times if a call fails.
2. **Raw layer**: each response is saved untouched as `raw/<vendor>/<date>.json`.
   The API only returns the latest 50 incidents, so these files are the history.
3. **Models**: SQL files in `models/` turn the raw JSON into staging tables (the
   latest version of each incident and each update), then into a star schema:
   `dim_vendor`, `dim_date`, `dim_impact`, `dim_component`, `fct_incident`,
   a bridge table between incidents and components, and a status history
   table. See [docs/star-schema.md](docs/star-schema.md).
4. **Build**: `src/build.py` runs the models in order and creates `warehouse.duckdb`.
5. **Schedule**: a GitHub Actions workflow runs fetch, build and the quality
   checks every day, then commits only the new raw snapshot to the repo.
   `warehouse.duckdb` is rebuilt each time.

## How to run it

```
pip install -r requirements.txt
python src/fetch.py
python src/build.py
```

## Tests

```
pytest
```
## Data quality

`src/checks.py` runs 6 checks after every build. Each one counts bad rows and
must return 0: duplicate incidents, negative durations, bridge rows without an
incident, incidents with more than one current status, duplicate components,
and a newest snapshot older than 2 days. If any check fails, the script exits
with code 1 and the daily run turns red. The raw snapshot is still saved.

## Docker

```
docker build -t status-watch .
docker run --rm -v "$(pwd)/raw:/app/raw" status-watch
```

The `-v` mount connects `raw/` on your computer to `/app/raw` in the container,
so the files survive after the container is removed.

## Known limits

1. Docker imported all its old incidents at once, so they share the same
   `created_at` (24 Aug 2026). Their durations are left empty.
2. Some vendors have a resolved time before the start. Those durations are left empty.
3. SendGrid and Twilio probably share one status page, so the same incidents
   may be stored twice.
4. Status history comes from incident updates only. For about 12 incidents the last update is not "resolved" 
   even though the vendor set resolved_at, so use resolved_at to decide if an incident is closed.

## Status

Working: daily fetch, star schema, quality checks and a live report page.