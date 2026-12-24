# Company Data and Solutions 2.0.0

Proposed release for review

## What changed

Each of the 484 companies opens on its newest available quarter. The earnings selector includes the fiscal quarter, fiscal year and report date. Switch between the first 968 reports without leaving the current tab. Future validated quarters extend the list.

Insights explain the selected period’s financial changes. Deep Analysis pairs the evidence with a proposed business action, a way to test it and measures to monitor. These are hypotheses. The reported numbers cannot establish what a pilot will achieve.

PostgreSQL now handles financial builds. Python checks SEC filings and matches comparable periods. GitHub Actions can refresh the archive on weekdays after explicit setup. Visitors use a static page, and the existing saved-company list remains available on the same browser and origin.

## Coverage and limits

The separate annual comparison covers 482 companies. Of the initial quarterly reports, 62 use calculated fourth-quarter amounts. The FedEx and FedEx Freight recast June quarters use March comparators. Jabil’s preliminary results may change. See [verification](verification.md) for the detailed exceptions and [methodology](architecture.md) for the calculations.

## Review checklist

- Open Nike and switch between Q2 and Q1 FY2027. Confirm the date, figures, Markets, Insights, Deep Analysis and Sources change together.
- Select Air Products and trace the margin comparison to its supporting reports. Check that the proposed production trial has a measurable outcome.
- Open NVIDIA and McDonald’s. Verify that the operating evidence applies to the selected quarter.
- Save a company and reload in the same browser. Compare Costco, Walmart and Target and check the annual dates.
- Review the [local test results](verification.md#test-coverage) and the pull request checks before publishing.

## Upgrade notes

A full rebuild requires PostgreSQL. For a static preview, use the packaged site with Node.js. [Setup and deployment](deployment.md) covers both paths and the separate steps to opt into scheduled updates.
