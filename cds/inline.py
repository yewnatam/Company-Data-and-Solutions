"""Fallback for multi-registrant filings absent from Company Facts."""
import gzip
import re
import time
import urllib.request
from decimal import Decimal, InvalidOperation
from lxml import etree

from .etl import TAGS, extract

X = '{http://www.xbrl.org/2003/instance}'
IX = '{http://www.xbrl.org/2013/inlineXBRL}'


def statement(client, cik, item, after, asof):
    acc, name = item['accessionNumber'], item['primaryDocument']
    if not re.fullmatch(r'\d{10}-\d{2}-\d{6}',acc) or not re.fullmatch(r'[\w.-]+\.html?',name):
        return []
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-','')}/{name}"
    if client.directory:
        path = client.directory / (acc+'.gz')
        if not path.exists():
            return []
        raw = gzip.decompress(path.read_bytes())
    else:
        time.sleep(.4)
        req = urllib.request.Request(url,headers={'User-Agent':client.agent})
        with urllib.request.urlopen(req,timeout=40) as f:
            raw = f.read()
        client.last = time.monotonic()
    root = etree.fromstring(raw,etree.XMLParser(resolve_entities=False,no_network=True))
    periods, units, tags, meta = {}, {}, {}, {}
    wanted = {t for values in TAGS.values() for t in values}
    for ctx in root.iter(X+'context'):
        if ctx.find('.//'+X+'segment') is not None or ctx.find(X+'scenario') is not None:
            continue
        if ctx.findtext('.//'+X+'identifier','').lstrip('0') != str(cik):
            continue
        periods[ctx.get('id')] = (ctx.findtext('.//'+X+'startDate'),ctx.findtext('.//'+X+'endDate'))
    for unit in root.iter(X+'unit'):
        name = '/'.join(m.text.split(':')[-1] for m in unit.iter(X+'measure') if m.text)
        units[unit.get('id')] = name
    for el in root.iter(IX+'nonNumeric'):
        if el.get('contextRef') in periods:
            meta[el.get('name')] = ''.join(el.itertext()).strip()
    fp = meta.get('dei:DocumentFiscalPeriodFocus')
    fy = meta.get('dei:DocumentFiscalYearFocus')
    # Reviewed 10-Q cover dates override erroneous DEI tags for these accessions only.
    repairs = {'0001037540-26-000019': ('Q1','2026'),
               '0001037540-26-000034': ('Q2','2026'),
               '0001037646-26-000051': ('Q2','2026')}
    fp, fy = repairs.get(acc, (fp,fy))
    if not fy or not fy.isdecimal() or fp not in ('FY','Q1','Q2','Q3'):
        return []
    for el in root.iter(IX+'nonFraction'):
        tag = el.get('name','').removeprefix('us-gaap:')
        unit = units.get(el.get('unitRef'))
        start,end = periods.get(el.get('contextRef'),(None,None))
        if not start or not end or tag not in wanted or unit not in ('USD','USD/shares'):
            continue
        try:
            text = ''.join(el.itertext()).strip().replace(',','')
            if text in ('—','-','–') and 'zero' in el.get('format','').lower():
                text = '0'
            val = Decimal(text).scaleb(int(el.get('scale','0')))
            if not val.is_finite():
                continue
            val = -val if el.get('sign')=='-' else val
        except (InvalidOperation,ValueError):
            continue
        fact = dict(start=start,end=end,fy=int(fy),fp=fp,form=item['form'],accn=acc,
                    filed=item['filingDate'],val=float(val))
        tags.setdefault(tag,{'units':{}})['units'].setdefault(unit,[]).append(fact)
    rows = extract({'cik':cik,'facts':{'us-gaap':tags}},after,asof)
    for r in rows:
        r['document'] = url
    return [r for r in rows if r['end']==item['reportDate']]
