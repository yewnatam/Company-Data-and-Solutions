# Reporting architecture

## Financial data

The October 2026 baseline in `data/raw`, `curated.json` and `reports.json` is frozen. Its annual comparisons retain the original 2025 and 2024 frames. `cds/periods.py` identifies each issuer’s original cutoff. The history layer reads subsequent fiscal periods from the filings, including fiscal years that differ from calendar years.

The [SEC data APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) supply submissions and Company Facts. `cds/etl.py` matches pairs within one filing using the same concept, currency and period lengths. For missing consolidated facts, `cds/inline.py` filters XBRL contexts by issuer and excludes segment contexts. Bank net revenue can use net interest plus noninterest income when both values are available. Percent growth is omitted for nonpositive prior values.

The dropdown starts at the issuer-specific period end in `data/quarter-starts.json`. At launch it contains two consecutive quarters for every issuer. New quarters appear first. The build rejects duplicates or gaps. Ten prior quarters use the original reviewed profiles. Older and annual data remain in the source files for analysis and comparison.

For Q4, a directly supplied release takes precedence. Otherwise `cds/quarters.py` matches a 10-K to the cumulative period in its Q3 filing. Each measure uses a common tag, currency and year start in both years. The difference yields Q4, including longer retail quarters at Costco and AutoZone. EPS and ratios are never subtracted. The annual and interim inputs are saved for reconciliation. Rounding, restatements or scope changes can produce differences from a separate earnings release. Review those exceptions before replacing a calculation. Item 2.02 announcements are associated only when a single event fits the date window. A filing date remains visible when the announcement is unconfirmed.

## Storage and output

The durable source is a set of checksum-verified, normalized JSON records in `data/editions`. Each record stores a CIK, period boundaries, fiscal label, prior interval, filing or announcement link and comparable amounts. The archive key uses CIK, period end and period type. Data changes are additive. Corrections and amendments require review before replacing a stored edition.

The PostgreSQL build creates the original annual schema and the release tables in a fresh schema. Foreign keys bind the paired amounts to each report. The growth view calculates changes against the paired comparison period. The exporter serializes the results into a local HTML file and an audit manifest, then rolls the transaction back. This keeps database credentials and database runtime off the website. See [schema](../sql/schema.sql) and [history](../sql/history.sql).

## Interpretation

`web/history.js` selects one record for all six tabs and keeps the open tab selected. New insights use year-over-year changes, income relative to sales and available expense measures. Each approved operating narrative applies to its named release only. `web/strategy.js` provides the proposals, three actions, KPIs, expected impact and evidence links. The high-priority rule flags losses, a revenue decline or a drop in income relative to revenue of more than one percentage point. Otherwise, an improved ratio is positive and remaining cases receive medium priority. These are CDS judgments.

The historical baseline preserves the original written analysis. New narratives use the current rule set, so editing the rules can change the wording of earlier generated views. Sector templates can repeat across companies. Detailed channel data and sales drivers require review when an issuer changes how it reports.

## Following one quarter through the build

```mermaid
flowchart TD
  A["SEC submissions"] --> B["Identify new fiscal periods"]
  B --> C["Match amounts in Company Facts or inline statements"]
  C --> D{"Complete quarterly pair?"}
  D -->|Yes| F["Check units, sources and continuity"]
  D -->|Missing Q4| E["Match annual and cumulative interim amounts"]
  E --> F
  D -->|Unresolved| G["Record for review"]
  F -->|Gap| G
  F -->|Valid| H["Store edition by issuer and period"]
  H --> I["Calculate comparisons in PostgreSQL"]
  I --> J["Build and test the static site"]
```

## Reading the measures

- **Absolute change** equals the current amount minus the comparison amount. A loss keeps its sign.
- **Growth** equals 100 times the change divided by the comparison amount when that amount is positive.
- **Operating margin** divides operating income by revenue. A move from 0.53% to 17.81% is an increase of 17.28 percentage points based on the displayed values. The calculations use the underlying amounts before rounding.
- **Calculated Q4** equals the full year less the cumulative period through Q3, computed separately for each year. A fiscal year label follows the issuer even when it differs from the calendar year.
- **Comparison dates** usually refer to the same quarter one year earlier. A sequential comparison uses an earlier quarter as labeled. The two visible options select reports, each with its own comparison interval.

A fresh report can supply financial comparisons before detailed operating measures are available. Report-specific commentary stays attached to its source period. Review [exceptions](verification.md) before comparing growth across issuers.
