import datetime
import json
import logging
import sys
import time
from pathlib import Path

import requests
import yaml

log = logging.getLogger("status-watch")


def load_vendors(path="vendors.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)["vendors"]


def fetch(url, attempts=3, timeout=10):
    for attempt in range(1, attempts + 1):
        try:
            resp = requests.get(url, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            log.warning("attempt %d/%d failed for %s: %s", attempt, attempts, url, e)
            if attempt == attempts:
                raise
            time.sleep(2 ** attempt)


def save(vendor, data, day):
    out = Path("raw") / vendor / f"{day}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2))
    return out


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    day = datetime.date.today().isoformat()
    failed = []

    for vendor in load_vendors():
        name = vendor["name"]
        try:
            data = fetch(vendor["url"])
            out = save(name, data, day)
            log.info("%s: saved %d incidents to %s", name, len(data["incidents"]), out)
        except Exception as e:
            log.error("%s: giving up: %s", name, e)
            failed.append(name)

    if failed:
        log.error("failed vendors: %s", ", ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()