"""Construct a comparable Q4 from matched annual and nine-month SEC facts."""
from datetime import date, timedelta

from .etl import TAGS, distance


def next_day(end):
    return (date.fromisoformat(end) + timedelta(days=1)).isoformat()


def fourth_quarter(doc, year, third):
    """Never subtract EPS, ratios, mismatched scopes or an individual Q3."""
    if (year['period'] != 'FY' or third['period'] != 'Q3'
            or year['issuer'] != third['issuer'] or year['issuer'] != int(doc['cik'])
            or year['currency'] != third['currency'] or year['fy'] != third['fy']
            or year['date'] <= third['date']):
        return None
    periods = [(year['start'], third['end'], year['end']),
               (year['prior'][0], third['prior'][1], year['prior'][1])]
    if any(not (245 <= distance(q, start) <= 290 and 76 <= distance(end, q) <= 112)
           for start, q, end in periods):
        return None
    if not all('accession' in report for report in (year, third)):
        return None
    taxonomy = doc['facts'].get('us-gaap', {})
    annual = {}
    interim = {}
    facts = {}
    for metric, tags in TAGS.items():
        if metric == 'eps':
            continue
        for tag in tags:
            values = taxonomy.get(tag, {}).get('units', {}).get(year['currency'], [])
            def pair(record, pos):
                pairs = [{v['val'] for v in values if v['accn']==record['accession']
                          and v['form']==record['kind'] and v.get('start')==period[0]
                          and v['end']==period[pos]} for period in periods]
                if all(len(v)==1 for v in pairs):
                    return [v.pop() for v in pairs]
            a, b = pair(year, 2), pair(third, 1)
            if a and b:
                annual[metric], interim[metric] = a, b
                facts[metric] = [tag, a[0]-b[0], a[1]-b[1]]
                break
    if not {'income','revenue'} <= facts.keys() or min(facts['revenue'][1:]) <= 0:
        return None
    result = {field:year[field] for field in ('issuer','date','currency','end','fy','accession','url')}
    result.update(period='Q4', kind='Calculated Q4', facts=facts, start=next_day(third['end']),
                  prior=[next_day(third['prior'][1]),year['prior'][1]],
                  nineMonths=third['url'], annualAmounts=annual, interimAmounts=interim)
    return result


def visible_quarters(history, first_end, archive_end=None):
    """Pin the first visible quarter once. Every later period stays selectable."""
    visible = sorted((r for r in history if r['period'] != 'FY' and r['end'] >= first_end),
                     key=lambda r: r['end'], reverse=True)
    ends = [r['end'] for r in visible]
    if archive_end:
        ends.append(archive_end)
    if len(ends) < 2 or ends[-1] != first_end or len(set(ends)) != len(ends):
        raise ValueError("Missing or duplicate starting quarter")
    for newer, previous in zip(visible, ends[1:]):
        if newer['start'] != next_day(previous):
            raise ValueError(f"Check quarter boundaries for {newer['issuer']} at {previous}")
    return visible
