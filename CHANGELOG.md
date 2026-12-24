# Changelog

## 2.0.0 — Unreleased

- Use Python 3.14, Node.js 26 LTS and PostgreSQL 17.11 for builds and verification.
- Start all 484 company histories with two consecutive quarters and retain future additions.
- Link report selection to all six tabs, supporting evidence and measurable business proposals.
- Move builds to PostgreSQL and validate SEC imports, calculated fourth quarters and report continuity.
- Add an optional weekday refresh, pull request checks and verified static exports for GitHub Pages and Vercel.

See the [release notes](docs/release.md) for the review checklist and reporting exceptions.

## 1.0.0 — 2026-10-29

Initial release of Company Data and Solutions.

- Search 484 supported company profiles by name or ticker.
- Browse companies by sector and save them in the browser.
- Compare two or three companies using matched annual reporting periods.
- Keep Saved and Compare in the top navigation; return to search with the CDS brand.
- Read Overview, Financials, Markets, Insights, Deep Analysis and Sources.
- Trace reported results to company publications and saved SEC data.
- Rebuild the static website through a Python and SQLite pipeline.
- Run automated data and interface checks before publishing.

The data is a saved reporting snapshot. This release does not refresh company
results or market prices automatically. Company-level recommendations are
analysis, not statements from management.
