"""Run a full-roster, repeatable refresh. Use --apply only in a working copy."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .etl import extract
from .inline import statement
from .history import key, read, save, validate
from .periods import archive, issuer
from .quarters import fourth_quarter, next_day
from .sec import Edgar, filing


# Additional 8-K disclosures without a new earnings period.
REVIEWED_EVENTS = {
    "0001628280-26-080871": "Aflac segment realignment",
    "0001140361-26-047409": "Broadridge investor outlook",
    "0001193125-26-466274": "Expeditors investor day",
    "0001193125-26-457594": "Expeditors investor update",
}


def calendar(sub):
    recent = sub['filings']['recent']
    return [dict(zip(recent, values)) for values in zip(*recent.values())]


def annotate(r, filings):
    acc = r['accession']
    statement = next((f for f in filings if f['accessionNumber']==acc),None)
    if statement and (statement['reportDate'] != r['end'] or statement['form'] != r['kind']):
        raise ValueError("SEC reporting dates do not match")
    events = [f for f in filings if f['form']=='8-K' and '2.02' in f['items']
              and r['end'] < f['reportDate'] <= f['filingDate'] <= r['date']]
    if len(events)==1:
        r.update(announcement=events[0]['reportDate'], event=filing(r['issuer'],events[0]['accessionNumber']))


def expand_quarters(doc, history, start, status, asof):
    """Add a matching Q4 when both statements are available. Flag uncertain filings."""
    reports = {key(r): r for r in history}
    for year in history:
        if year['period'] != 'FY' or year['end'] <= start:
            continue
        if (year['issuer'],year['end'],'Q4') in reports:
            continue
        thirds = [r for r in history if r['period']=='Q3' and r['fy']==year['fy']
                  and year['start'] < r['end'] < year['end']]
        q = fourth_quarter(doc, year, thirds[0]) if len(thirds)==1 else None
        if q:
            for field in ('announcement','event'):
                if field in year:
                    q[field] = year[field]
            validate(q, asof)
            reports[key(q)] = q
        else:
            status.setdefault('review_q4', []).append(year['end'])
    return reports


def run(root, client, asof, apply=False):
    snapshot = json.loads((root/'dist/catalog.json').read_text())
    editions = read(root)
    starts = json.loads((root/'data/quarter-starts.json').read_text())
    original = len(editions)
    previous = set(editions)
    latest_quarters = {}
    for cik, end, period in previous:
        if period != 'FY':
            latest_quarters[cik] = max(end, latest_quarters.get(cik, ''))
    extras = {key(r):r for r in json.loads((root/'data/operating.json').read_text())}
    for k,r in extras.items():
        if 'facts' in r and r['date'] <= asof:
            validate(r, asof)
            editions.setdefault(k,r)
    stats = {}
    for c in snapshot['companies']:
        cik = issuer(c)
        start,_ = archive(c,snapshot['curated'])
        status = stats[str(cik)] = {'symbol':c['t'][0], 'added':0}
        try:
            filings = calendar(client.get(cik, submissions=True))
            latest = [f for f in filings if f['form'] in ('10-K','10-Q','20-F')
                      and f['filingDate'] <= asof and f['reportDate'] > start]
            changes = {}
            doc = client.get(cik)
            rows = extract(doc,start,asof)
            valid = {r['accession']:r for r in rows if abs(r['fy']-int(r['end'][:4])) <= 1}
            for item in latest:
                if item['accessionNumber'] not in valid:
                    for r in statement(client,cik,item,start,asof):
                        if abs(r['fy']-int(r['end'][:4])) <= 1:
                            valid[r['accession']] = r
            for r in valid.values():
                annotate(r,filings)
                r.update(extras.get(key(r),{}))
                validate(r,asof)
                if key(r) not in editions:
                    changes.setdefault(key(r),r)
            history = [r for r in editions.values() if r['issuer']==cik] + list(changes.values())
            candidates = expand_quarters(doc, history, starts[str(cik)], status, asof)
            # Do not publish a quarter across a missing period. Other issuers can proceed.
            last_end = latest_quarters.get(cik, start)
            for k, r in sorted(candidates.items()):
                if k in previous:
                    continue
                if r['period'] != 'FY':
                    if r['start'] != next_day(last_end):
                        status.setdefault('review_gap', []).append(r['end'])
                        editions.pop(k, None)
                        continue
                    last_end = r['end']
                editions[k] = r
            status['added'] = sum(k[0]==cik for k in editions.keys()-previous)
            ends = {k[1] for k in editions if k[0]==cik}
            status['through'] = max(ends | {start})
            missing = {f['reportDate'] for f in latest} - ends
            if missing:
                status['unmatched'] = sorted(missing)
            last = max([r['date'] for r in editions.values() if r['issuer']==cik]+[start])
            if any(f['form']=='8-K' and '2.02' in f['items'] and f['accessionNumber'] not in REVIEWED_EVENTS and last < f['filingDate'] <= asof for f in filings):
                status['review'] = 'Check newer earnings exhibit'
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            status['error'] = str(exc)[:120]
    failures = sum('error' in s for s in stats.values())
    audit = dict(asof=asof,checked=len(stats),failed=failures,added=len(editions)-original,issuers=stats)
    (root/'.build').mkdir(exist_ok=True)
    (root/'.build/refresh.json').write_text(json.dumps(audit,indent=2))
    print({k:v for k,v in audit.items() if k!='issuers'})
    if failures:
        raise ValueError("Incomplete scan. Last published reports retained. See .build/refresh.json")
    if apply and len(editions)>original:
        save(root, editions)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--as-of',default=datetime.now(timezone.utc).date().isoformat())
    args = parser.parse_args()
    run(Path(__file__).resolve().parents[1],Edgar(args.cache),args.as_of,args.apply)
