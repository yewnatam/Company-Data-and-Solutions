"""Validate each new edition before making it selectable. Old editions are immutable."""
import hashlib
import json
import math
import re
from datetime import date
from urllib.parse import urlsplit

from .etl import TAGS, distance
from .periods import archive, issuer, load_history
from .sec import filing
from .quarters import visible_quarters, next_day


def key(r):
    return r['issuer'], r['end'], r['period']


def validate(r, asof):
    cik, end, fp = key(r)
    if fp not in ('Q1','Q2','Q3','Q4','FY') or not 0 < cik < 10**10:
        raise ValueError('Invalid issuer or period')
    if not end <= r['date'] <= asof or abs(r['fy']-date.fromisoformat(end).year)>1:
        raise ValueError("Inconsistent fiscal date")
    date.fromisoformat(r['date'])
    prior_start, prior_end = r['prior']
    limits = (335,395) if fp == "FY" else (75,112 if cik == 56873 or (fp == "Q4" and cik in (866787,909832)) else 104)
    for duration in (distance(end,r['start']), distance(prior_end, prior_start)):
        if not limits[0] <= duration <= limits[1]:
            raise ValueError("Period duration differs")
    if r.get('basis') == 'sequential':
        if (cik not in (1048911,2082247) or fp!='Q2' or end!='2026-06-30'
                or next_day(prior_end)!=r['start'] or prior_start!='2026-01-01'):
            raise ValueError("Unexpected sequential comparison")
    elif 'basis' in r or not 350 <= distance(end, prior_end) <= 380:
        raise ValueError("Prior year mismatch")
    if r['currency'] != ('TWD' if cik == 1046179 else 'USD'):
        raise ValueError("Currency mismatch")
    if 'accession' in r:
        if not re.fullmatch(r'\d{10}-\d\d-\d{6}',r['accession']) or r['url'] != filing(cik,r['accession']):
            raise ValueError("Filing mismatch")
    if 'announcement' in r and not end <= r['announcement'] <= r['date']:
        raise ValueError('Invalid announcement')
    for field in ('url','release','earlier','event','document','nineMonths'):
        if field in r:
            url = urlsplit(r[field])
            if url.scheme != "https" or not url.hostname or url.username:
                raise ValueError("Unsafe source")
    if r['kind'] == 'Calculated Q4':
        if fp != 'Q4' or 'eps' in r['facts'] or not r.get('nineMonths'):
            raise ValueError("Missing nine-month filing or non-additive metric")
        for metric, (_, a, b) in r['facts'].items():
            totals, ytd = r['annualAmounts'][metric], r['interimAmounts'][metric]
            if [a, b] != [totals[i] - ytd[i] for i in (0, 1)]:
                raise ValueError("Calculated Q4 does not reconcile")
    for metric,(tag,a,b) in r['facts'].items():
        if metric not in TAGS or not tag or not all(type(v) in (float,int) and math.isfinite(v) for v in (a,b)):
            raise ValueError("Invalid financial measure")
    if not {'income','revenue'} <= r['facts'].keys() or min(r['facts']['revenue'][1:]) <= 0:
        raise ValueError("Missing comparable financials")


def read(root):
    folder = root/'data/editions'
    if not folder.exists():
        return {}
    editions = {}
    for name,checksum in json.loads((folder/'index.json').read_text()).items():
        if not re.fullmatch('part-[0-9]+.json',name):
            raise ValueError("Invalid history path")
        data = (folder/name).read_bytes()
        if hashlib.sha256(data).hexdigest() != checksum:
            raise ValueError("Damaged history file " + name)
        for r in json.loads(data):
            validate(r, date.today().isoformat())
            if key(r) in editions:
                raise ValueError("Duplicate report")
            editions[key(r)] = r
    return editions


def save(root, editions):
    folder = root/'data/editions'
    folder.mkdir(exist_ok=True)
    groups, index = {}, {}
    for k,r in sorted(editions.items()):
        groups.setdefault(f"part-{k[0] % 48:02d}.json", []).append(r)
    for name,values in groups.items():
        raw = ('[\n'+',\n'.join(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
                                for v in values)+'\n]\n').encode()
        index[name] = hashlib.sha256(raw).hexdigest()
        (folder/name).write_bytes(raw)
    (folder/'index.json').write_text(json.dumps(index,sort_keys=True,indent=2)+'\n')


def attach(db, root, payload):
    records = read(root)
    histories = load_history(db,root,records.values())
    starts = json.loads((root/'data/quarter-starts.json').read_text())
    for company in payload['companies']:
        cik = issuer(company)
        end, label = archive(company,payload['curated'])
        if company.get('profile'):
            company['archiveLabel'] = label
        company['editions'] = visible_quarters(histories.pop(str(cik), []),
            starts[str(cik)], end if company.get('profile') else None)
    payload['coverage']['visible_quarters'] = sum(len(c['editions']) + int('archiveLabel' in c)
                                                  for c in payload['companies'])
    if histories:
        raise ValueError("Unknown issuer in history")
    payload['coverage']['new_editions'] = len(records)
    payload['coverage']['companies_updated'] = len({k[0] for k in records})
