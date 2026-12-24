# Source guide

| Task | Start here |
| --- | --- |
| Check runtime versions | [Python 3.14](../.python-version) and [Node.js 26 LTS](../package.json). The verification and refresh workflows start PostgreSQL 17.11. |
| Run the site | [README](../README.md), [packaging](../scripts/package.mjs) and [hosting](deployment.md) |
| Trace the baseline | [Data selection](data.md), [publication methods](company_reports.md) and [annual coverage](coverage.md) |
| Check filing dates | [SEC client](../cds/sec.py), [period rules](../cds/periods.py) and [refresh](../cds/refresh.py) |
| Match comparable amounts | [Company Facts](../cds/etl.py), [inline statements](../cds/inline.py) and [Q4 calculations](../cds/quarters.py) |
| Inspect report history | [Editions](../data/editions), [first visible periods](../data/quarter-starts.json) and [operating evidence](../data/operating.json) |
| Reproduce calculations | [Database connection](../cds/database.py), [annual schema](../sql/schema.sql), [history views](../sql/history.sql) and [Costco walkthrough](analysis_walkthrough.md) |
| Follow a selection | [Web history](../web/history.js), [recommendations](../web/strategy.js) and [saved companies](saved_compare.md) |
| Validate changes | [Tests](../tests), [verification notes](verification.md) and [GitHub workflows](../.github/workflows) |
| Review a release | [GitHub process](github.md), [release notes](release.md) and [changelog](../CHANGELOG.md) |
