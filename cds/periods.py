"""Fiscal labels come from filings. Dates identify versions, including 53-week years."""
from datetime import date
import json
import re

EXTERNAL = {"original_spacex": 1181412, "original_tsmc": 1046179}


def issuer(company):
    return EXTERNAL.get(company["id"], company["id"])


def archive(company, curated):
    if not company.get("profile"):
        return company["p"][0][1], "Annual · " + company["p"][0][1]
    p = curated[company["profile"]]
    quarter, year, month, day, calendar = re.fullmatch(
        r"Fiscal (Q[1-4]) (\d+) · ended (\w+)\.? (\d+), (\d+)", p["period"]).groups()
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    end = date(int(calendar), months.index(month[:3])+1, int(day))
    published = p["sources"][0]["meta"].split(" · ")[-1].replace(".", "")
    return end.isoformat(), f"{quarter} FY{year} · {published}"


def load_history(db, root, records):
    db.executescript((root / "sql/history.sql").read_text())
    for r in records:
        key = r["issuer"], r["end"], r["period"]
        db.execute("INSERT INTO releases VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                   (*key[:2], r["start"], r["fy"], r["period"], r["date"],
                    r["currency"], json.dumps(r, ensure_ascii=False)))
        db.executemany("INSERT INTO release_facts VALUES (%s,%s,%s,%s,%s,%s,%s)",
                       [(*key, metric, *pair) for metric, pair in r["facts"].items()])
    changes = {}
    for row in db.execute("SELECT issuer,period_end,period,metric,percent_change FROM growth"):
        changes.setdefault(tuple(row[:3]), {})[row[3]] = row[4]
    result = {}
    for row in db.execute("SELECT issuer,period_end,period,document FROM releases "
                          "ORDER BY issuer, period_end DESC, period DESC"):
        r = json.loads(row[3])
        r["growth"] = changes[tuple(row[:3])]
        result.setdefault(str(row[0]), []).append(r)
    return result
