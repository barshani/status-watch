# status-watch
 
status-watch collects incident data from the public status pages of 18 cloud
vendors every day. It keeps an untouched raw copy of each response, then
cleans it into tables in DuckDB. The pipeline is tested with pytest, runs on
a schedule with GitHub Actions, and can also run in Docker.
 
## How it works
 
1. **Fetch**: `src/fetch.py` reads the vendor list from `vendors.yaml`, calls each
   status API, and retries up to 3 times if a call fails.
2. **Raw layer**: each response is saved untouched as `raw/<vendor>/<date>.json`.
   The API only returns the latest 50 incidents, so these files are the history.
3. **Staging models**: SQL files in `models/` turn the raw JSON into tables, and
   keep only the latest version of each incident and each update.
4. **Build**: `src/build.py` runs the models in order and creates `warehouse.duckdb`.
5. **Schedule**: a GitHub Actions workflow runs steps 1 to 4 every day and commits
   only the new raw snapshot to the repo. `warehouse.duckdb` is rebuilt each time.
 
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
 
## Docker
 
```
docker build -t status-watch .
docker run --rm -v "$(pwd)/raw:/app/raw" status-watch
```
 
The `-v` mount connects `raw/` on your computer to `/app/raw` in the container,
so the files survive after the container is removed.
 
## Status
 
Work in progress. Next: a dimensional model (star schema) and a report page.
 