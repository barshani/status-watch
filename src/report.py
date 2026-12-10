import html
from pathlib import Path

import duckdb


def make_table(columns, rows):
    parts = ["<table>", "<tr>"]
    for name in columns:
        parts.append(f"<th>{html.escape(str(name))}</th>")
    parts.append("</tr>")
    for row in rows:
        parts.append("<tr>")
        for value in row:
            parts.append(f"<td>{html.escape(str(value))}</td>")
        parts.append("</tr>")
    parts.append("</table>")
    return "".join(parts)


def main():
    con = duckdb.connect("warehouse.duckdb", read_only=True)

    page = [
        "<html><head><meta charset='utf-8'><title>status-watch</title></head><body>",
        "<h1>status-watch</h1>",
        "<p>Incidents from the public status pages of 18 cloud vendors.</p>",
    ]

    for path in sorted(Path("reports").glob("*.sql")):
        cur = con.execute(path.read_text())
        columns = [c[0] for c in cur.description]
        rows = cur.fetchall()
        page.append(f"<h2>{html.escape(path.stem)}</h2>")
        page.append(make_table(columns, rows))

    page.append("</body></html>")

    out = Path("docs/index.html")
    out.parent.mkdir(exist_ok=True)
    out.write_text("".join(page), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()