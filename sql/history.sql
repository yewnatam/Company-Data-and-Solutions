-- Each edition is independent of the original annual comparison, including its dates.
CREATE TABLE releases (
    issuer INTEGER NOT NULL CHECK (issuer > 0),
    period_end TEXT NOT NULL,
    period_start TEXT NOT NULL,
    fiscal_year INTEGER NOT NULL,
    period TEXT NOT NULL CHECK (period IN ('Q1','Q2','Q3','Q4','FY')),
    published TEXT NOT NULL,
    currency TEXT NOT NULL CHECK (currency IN ('USD','TWD')),
    document TEXT NOT NULL,
    PRIMARY KEY (issuer, period_end, period),
    CHECK(period_start < period_end AND period_end <= published)
);
CREATE TABLE release_facts (
    issuer INTEGER NOT NULL,
    period_end TEXT NOT NULL,
    period TEXT NOT NULL,
    metric TEXT NOT NULL,
    concept TEXT NOT NULL,
    amount DOUBLE PRECISION NOT NULL,
    previous DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (issuer, period_end, period, metric),
    FOREIGN KEY (issuer, period_end, period) REFERENCES releases(issuer, period_end, period)
);
CREATE VIEW growth AS
SELECT *, amount - previous AS delta,
 CASE WHEN previous > 0 THEN 100.0 * (amount - previous) / previous END AS percent_change
FROM release_facts;
