# Company Data and Solutions

Explore quarterly earnings for **484 companies**. Select a quarter to see what changed, how the business could respond, and which figures support that interpretation.

[Open the live website](https://yewnatam.github.io/Company-Data-and-Solutions/) · [Financial methodology](docs/architecture.md) · [SQL walkthrough](docs/analysis_walkthrough.md) · [Release notes](docs/release.md)

![CDS home page with company search, quick reports and sector browsing](docs/images/home.png)

## Try a business question

**Where did Nike lose wholesale revenue?** Open Nike, select Q2 FY2027 and go to Markets. Greater China wholesale revenue decreased from $767 million to $466 million. That $301 million decline represents about 74% of the $409 million decline in total Greater China revenue. In Deep Analysis, review the proposed replenishment trial and its success measures. Switch to Q1 to see that quarter’s figures and recommendations.

**How much of a company's revenue became operating income?** Search for Air Products (APD). Its calculated operating margin rose from 0.53% a year earlier to 17.81% in Q4 FY2026. The proposed production trial asks whether fewer changeovers could help sustain margins. The filings alone cannot tell us which line to choose or whether the trial would work.

![Air Products quarterly evidence and proposed business actions](docs/images/analysis.png)

## Explore the reports

- Each company starts with two consecutive quarters. A validated new quarter appears first as **Latest report**, and the earlier quarters remain selectable.
- Overview, Financials, Markets, Insights, Deep Analysis and Sources follow the selected report. Sources identifies the filings behind calculated figures.
- Save companies in the current browser. Compare two or three companies using the separate annual dataset covering 482 issuers.

| Nike quarterly overview | Annual comparison |
| --- | --- |
| [![Nike earnings overview](docs/images/overview.png)](docs/images/overview.png) | [![Costco, Walmart and Target comparison](docs/images/comparison.png)](docs/images/comparison.png) |

## How it works

Python matches SEC filings by company, fiscal period, currency and accounting concept. PostgreSQL validates the relationships and calculates changes. JavaScript renders the interactive report from a static export. The website runs without database credentials or a persistent database server.

```mermaid
flowchart LR
  A["SEC filings and company releases"] --> B["Python extraction and validation"]
  B --> C["Versioned financial records"]
  C --> D["PostgreSQL calculations"]
  D --> E["Interactive HTML report"]
```

The initial release contains **968 selectable quarters**. For 62 fourth quarters, CDS calculates comparable amounts from annual and cumulative interim statements. FedEx and FedEx Freight use sequential comparisons for their recast June quarters. The ten original profiles retain their reviewed commentary. Other proposals follow financial and industry rules, and companies in the same industry can share a suggested experiment.

[Read the methodology and reporting exceptions](docs/architecture.md) · [Review validation results](docs/verification.md)

## Run the packaged site

With Node.js 26 LTS, run the following from the repository root.

```sh
node scripts/package.mjs
```

Open `public/index.html` in a browser. The command checks the saved package against its inputs. Only links to external sources require internet access.

## Rebuild and test

Use Python 3.14, Node.js 26 LTS and PostgreSQL 17.11. The example assumes a running local PostgreSQL server and a role that can create a database. If using an existing development database, skip `createdb` and set the connection URL accordingly.

```sh
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
createdb cds_dev
export CDS_DATABASE_URL=postgresql:///cds_dev
python -m cds build
python -m unittest discover -s tests
CDS_PREBUILT=1 node --test tests/web.test.cjs
python -m cds report --company COST
python -m cds queries
```

The database role needs permission to create a schema. Builds run in isolated transactions and roll back their temporary schemas. Keep credentials outside the repository. The report and query commands use the annual comparison data.

## Refresh and publish

The weekday refresh is opt-in. It checks for new filings and validates them before updating the packaged site. The release can be served by GitHub Pages or Vercel. See [setup and deployment](docs/deployment.md) for the dry run, scheduling, publication safeguards and recovery steps.

[Source guide](docs/files.md) · [Original annual coverage](docs/coverage.md) · [Changelog](CHANGELOG.md)
