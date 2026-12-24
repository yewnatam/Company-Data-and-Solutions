"""Extract paired period facts, matching scope, document, currency and fiscal period."""
from collections import defaultdict, Counter
from datetime import date
from .ingest import REVENUE, INCOME
from .sec import filing

TAGS = {
    "revenue": REVENUE + ("Revenue",),
    "income": INCOME + ("NetIncomeLossAvailableToCommonStockholdersBasic",),
    "netInterest": ("InterestIncomeExpenseNet",),
    "fees": ("NoninterestIncome",),
    "operating": ("OperatingIncomeLoss", "ProfitLossFromOperatingActivities"),
    "gross": ("GrossProfit",),
    "rd": ("ResearchAndDevelopmentExpense",),
    "marketing": ("SellingGeneralAndAdministrativeExpense",),
    "interest": ("InterestExpenseNonOperating",),
    "provision": ("ProvisionForLoanLeaseAndOtherLosses",),
    "eps": ("EarningsPerShareDiluted", "DilutedEarningsLossPerShare"),
}


# The following DEI year tags conflict with the issuers’ own quarter labels.
YEAR_BY_ACCESSION = {
    '0001193125-26-389274': 2027,  # Oracle Q1
    '0001193125-26-380207': 2027,  # NetApp Q1
    '0001193125-26-483827': 2027,  # NetApp Q2
    '0000820318-26-000023': 2027,  # Coherent, fiscal year ends in June
    '0001521332-26-000048': 2026,  # Aptiv
    '0001037646-26-000074': 2026,  # Mettler-Toledo
}


def distance(a, b):
    return (date.fromisoformat(a) - date.fromisoformat(b)).days


def extract(doc, after, asof):
    cik = int(doc["cik"])
    currency = 'TWD' if cik == 1046179 else 'USD'
    filings = defaultdict(lambda: defaultdict(list))
    taxonomy = doc['facts'].get('us-gaap') or doc['facts'].get('ifrs-full', {})
    for metric, tags in TAGS.items():
        for tag in tags:
            unit = currency + ('/shares' if metric == 'eps' else '')
            for f in taxonomy.get(tag, {}).get('units', {}).get(unit, []):
                if f.get('form') not in ('10-Q', '10-K', '20-F') or not f.get('start'):
                    continue
                fp = f.get('fp')
                if not f.get('fy') or fp not in ('Q1','Q2','Q3','FY') or not after < f["filed"] <= asof:
                    continue
                duration = distance(f['end'], f['start'])
                if (335 <= duration <= 395 if fp == 'FY' else 75 <= duration <= (112 if cik == 56873 else 104)):
                    filings[f['accn']][tag].append(f)
    records = []
    for accession, fields in filings.items():
        rows = [f for group in fields.values() for f in group]
        end = max(f['end'] for f in rows)
        if end <= after:
            continue
        anchor = next(f for f in rows if f['end'] == end)
        if not 0 <= distance(anchor['filed'], end) <= 180:
            continue
        # Select one exact current/prior pair for every measure, never mix YTD with quarters.
        periods = Counter((f["start"], f["end"]) for f in rows)
        start = max((k for k in periods if k[1] == end), key=periods.get)[0]
        prior = [p for p in periods if 350 <= distance(end,p[1]) <= 380
                 and abs(distance(end,start) - distance(p[1],p[0])) <= 9]
        if not prior:
            continue
        prev = max(prior, key=periods.get)
        facts = {}
        for key, tags in TAGS.items():
            for tag in tags:
                pairs = [{f['val'] for f in fields.get(tag,[]) if (f['start'],f['end']) == p}
                         for p in [(start,end), prev]]
                if all(len(v) == 1 for v in pairs):
                    facts[key] = [tag, pairs[0].pop(), pairs[1].pop()]
                    break
        if 'revenue' not in facts and 'netInterest' in facts and 'fees' in facts:
            facts['revenue'] = ['Net interest + noninterest income',
                                *[facts['netInterest'][j]+facts['fees'][j] for j in (1,2)]]
        if not {"revenue", "income"} <= facts.keys():
            continue
        records.append(dict(issuer=cik, start=start, end=end, prior=list(prev),
                            period=anchor['fp'], fy=YEAR_BY_ACCESSION.get(accession,anchor['fy']), date=anchor['filed'],
                            kind=anchor['form'], accession=accession, currency=currency,
                            url=filing(cik,accession), facts=facts))
    return sorted(records, key=lambda r:(r['end'], r['date']))
