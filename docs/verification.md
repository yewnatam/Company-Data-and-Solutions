# Release verification

A [December 24, 2026 recheck](../data/filing-check-2026-12-24.json) of SEC submission metadata for all 484 issuers found no newer full quarter to add. This check covered filing availability. The financial values come from the saved statements and releases.

## December 23 import

The first scan checked 484 issuers and added 1,492 distinct report editions, including 61 fiscal years. Each issuer received at least one new period. Replaying the same saved SEC responses produced zero additions. The original records remain in the archive. The [scan log](../data/coverage-2026-12-23.json) counts the initial additions, including reviewed supplements. The source inputs for the next run can differ as filings change.

The update checked issuer identifiers, periods, matched comparison values, positive revenue bases, units, source addresses and archive checksums programmatically. Results depend on SEC coverage. This was not an independent audit of every reported amount. Annual comparisons remain separate from the newer company reports.

## Two-quarter starting point

The December 23 roster now has 968 selectable quarters. Of 66 added periods, 62 use matched annual and cumulative interim figures. Clorox and Cardinal Health use fourth-quarter earnings releases. FedEx and FedEx Freight use quarterly statements recast for their calendar changes. Their June results compare with March and appear under the June period end. The September results retain their year-over-year comparisons.

The fiscal labels on Oracle Q1 and NetApp Q1 and Q2 follow the companies’ FY2027 announcements. Quarter selection uses actual period boundaries. An offline repeat scan of the 66 backfilled issuers produced zero additions. The full dropdown tests cover the period label, sources, analysis, recommendations and comparisons. Growth tests exercise three through five reports.

## Exceptions reviewed

- Apple, Nike, TSMC and several early earnings releases needed statement data outside the standard recurring feed. [Operating evidence](../data/operating.json) holds source links and report-specific values. Jabil’s release is preliminary.
- Kroger’s first quarter covered sixteen weeks. BXP used annual period tags in two quarterly filings. Mettler-Toledo, Coherent and Aptiv had mismatched fiscal-year tags. The code limits the relevant corrections to those specific filings or issuer.
- Ferguson changed its year end. The two Q1 FY2026 reports cover different dates. Use the end date in the selector to distinguish them.
- Aflac’s segment realignment, Broadridge’s investor outlook and Expeditors’ investor communications did not establish new quarterly periods. Their 8-K references appear in the refresh code.
- Nike’s China wholesale share of the decline uses (767 − 466) / (1,423 − 1,014). McDonald’s U.S. comparable sales trailed global growth by 1.7 points. NVIDIA’s Data Center share uses 107.6 / 115.844. Those findings do not establish the outcome of any proposed intervention.

## Test coverage

All 41 Python tests and 42 JavaScript tests passed locally with Python 3.14.11, Node.js 26.15.1 and PostgreSQL 17.11. The unpacked site matched the database build byte for byte under both `C` and `en_US.UTF-8` database locales. The export uses a fixed sort order for search aliases so punctuation and spaces sort consistently across servers. The three workflows passed actionlint. These results apply to the initial 968-quarter build.

The Python suite checks the financial model and source validation with PostgreSQL. Node tests run the web scripts with a simulated DOM and check every new selection, each saved baseline and all six tabs. The prebuilt HTML is checked against its manifest. These checks do not cover every physical device, the hosted GitHub Actions runner or a live Vercel deployment.
