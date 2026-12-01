import datetime
import json
from pathlib import Path

import requests

VENDOR = "github"
URL = "https://www.githubstatus.com/api/v2/incidents.json"
resp = requests.get(URL, timeout=10)
resp.raise_for_status()
data = resp.json()

today = datetime.date.today().isoformat()
out = Path("raw") / VENDOR / f"{today}.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(data, indent=2))

print(f"saved {len(data['incidents'])} incidents to {out}")