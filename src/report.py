import html
from datetime import datetime, timezone
from pathlib import Path

import duckdb

REPORTS = [
    ("vendor_reliability", "Reliability by vendor",
     "Number of incidents and median hours to resolve, per vendor. "
     "Median is used because a few very long incidents would distort an average."),
    ("top_components", "Most affected components",
     "The 10 components with the most distinct incidents across all vendors."),
    ("incidents_per_month", "Incidents per month",
     "Status APIs return only each vendor's latest 50 incidents, so months "
     "before late 2026 have only a few old incidents. Full history builds up daily."),
]

CSS = """
body { font-family: system-ui, sans-serif; background: #f6f7f9; color: #1f2937;
       margin: 0; line-height: 1.5; }
main { max-width: 860px; margin: 0 auto; padding: 32px 20px 64px; }
h1 { font-size: 2rem; margin-bottom: 4px; }
h2 { font-size: 1.3rem; margin: 40px 0 4px; }
.sub { color: #6b7280; margin-top: 0; }
.note { color: #6b7280; font-size: 0.9rem; margin: 0 0 12px; }
.card { background: #fff; border: 1px solid #e5e7eb; border-radius: 10px;
        overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
th, td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #f0f1f3; }
th { background: #f9fafb; font-size: 0.8rem; text-transform: uppercase;
     letter-spacing: 0.04em; color: #6b7280; }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
tr:last-child td { border-bottom: none; }
tbody tr:hover { background: #f9fafb; }
footer { margin-top: 48px; color: #6b7280; font-size: 0.85rem; }
a { color: #2563eb; }
"""


def make_table(columns, rows):
    parts = ["<table><thead><tr>"]
    for i, name in enumerate(columns):
        label = html.escape(str(name).replace("_", " "))
        parts.append(f"<th>{label}</th>")
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>")
        for value in row:
            cls = ' class="num"' if isinstance(value, (int, float)) else ""
            text = "" if value is None else html.escape(str(value))
            parts.append(f"<td{cls}>{text}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table>")
    return "".join(parts)


def main():
    con = duckdb.connect("warehouse.duckdb", read_only=True)

    page = [
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        "<title>status-watch</title>",
        f"<style>{CSS}</style></head><body><main>",
        "<h1>status-watch</h1>",
        "<p class='sub'>Incidents from the public status pages of 18 cloud vendors, "
        "collected daily.</p>",
    ]

    for name, title, note in REPORTS:
        cur = con.execute(Path("reports", f"{name}.sql").read_text())
        columns = [c[0] for c in cur.description]
        rows = cur.fetchall()
        page.append(f"<h2>{html.escape(title)}</h2>")
        page.append(f"<p class='note'>{html.escape(note)}</p>")
        page.append(f"<div class='card'>{make_table(columns, rows)}</div>")

    built = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    page.append(
        f"<footer>Built {built}. "
        "<a href='https://github.com/barshani/status-watch'>Source on GitHub</a>"
        "</footer></main></body></html>"
    )

    out = Path("docs/index.html")
    out.parent.mkdir(exist_ok=True)
    out.write_text("".join(page), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()