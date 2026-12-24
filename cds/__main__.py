"""Build the CDS website or export its SQL comparisons."""

import argparse
import csv
import psycopg
import sys
from contextlib import closing
from .build import make_database, verify_sources
from .ingest import collect
from pathlib import Path

from .build import build
from .ingest import normalize

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description="CDS 2.0 reporting workspace")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build")
    commands.add_parser("queries")
    report = commands.add_parser("report")
    report.add_argument("--company")
    arguments = parser.parse_args()
    try:
        if arguments.command == "build":
            path = build(ROOT)
            print(f"Built {path.relative_to(ROOT)}")
            return 0
        verify_sources(ROOT)
        companies, _, _ = collect(ROOT / "data")
        with closing(make_database(ROOT, companies)) as db:
            if arguments.command == "queries":
                cursor = db.execute((ROOT / "sql/portfolio_queries.sql").read_text())
                writer = csv.writer(sys.stdout)
                while True:
                    writer.writerow([c.name for c in cursor.description])
                    writer.writerows(cursor)
                    if not cursor.nextset():
                        break
                return 0
            cik = None
            if arguments.company:
                row = db.execute("SELECT cik FROM aliases WHERE alias = %s", (normalize(arguments.company),)).fetchone()
                if row is None:
                    parser.error("Company is not in this supported snapshot")
                cik = row[0]
            rows = db.execute("SELECT * FROM comparisons WHERE (CAST(%s AS INTEGER) IS NULL OR cik = %s) ORDER BY cik, metric", (cik, cik)).fetchall()
            writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(dict(row) for row in rows)
        return 0
    except (OSError, ValueError, psycopg.Error) as error:
        print(f"CDS: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
