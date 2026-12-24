import copy
import json
import unittest
from pathlib import Path

from cds.history import read, validate
from cds.quarters import visible_quarters
from cds.refresh import expand_quarters

ROOT = Path(__file__).resolve().parents[1]


class QuarterTests(unittest.TestCase):
    def test_pin_start_and_grow_through_year_end(self):
        reports = [dict(period=p, start=start, end=end, issuer=1) for p,start,end in [
            ('Q1','2026-01-01','2026-03-31'),('Q2','2026-04-01','2026-06-30'),
            ('Q3','2026-07-01','2026-09-30'),('FY','2026-01-01','2026-12-31'),
            ('Q4','2026-10-01','2026-12-31'),('Q1','2027-01-01','2027-03-31'),
            ('Q2','2027-04-01','2027-06-30')]]
        for length, expected in [(3,2),(4,2),(5,3),(6,4),(7,5)]:
            subset = reports[:length]
            rows = visible_quarters(subset,'2026-06-30')
            self.assertEqual(len(rows),expected)
            self.assertEqual(rows[-1],reports[1])
            self.assertNotIn('FY',[r['period'] for r in rows])
        with self.assertRaises(ValueError):
            visible_quarters(reports[:3]+reports[5:],'2026-06-30')
        with self.assertRaises(ValueError):
            visible_quarters(reports+[reports[-1]],'2026-06-30')

    def test_calculated_q4_from_paired_facts_and_repeat_refresh(self):
        records = read(ROOT)
        y = records[829224,'2026-09-27','FY']
        t = records[829224,'2026-06-28','Q3']
        saved = records[829224,'2026-09-27','Q4']
        tags = {}
        for metric, (tag, *_) in saved['facts'].items():
            values = []
            for row,field in [(y,'annualAmounts'),(t,'interimAmounts')]:
                for i, (start, end) in enumerate([(y['start'],row['end']),(y['prior'][0],row['prior'][1])]):
                    values.append(dict(start=start,end=end,accn=row['accession'],form=row['kind'],
                                       val=saved[field][metric][i]))
            tags[tag] = {'units':{'USD':values}}
        doc = {'cik':829224,'facts':{'us-gaap':tags}}
        def run(history, status):
            return expand_quarters(doc,history,'2026-06-28',status,'2026-12-23')
        first = run([y,t],{})
        self.assertEqual(first[829224,'2026-09-27','Q4'],saved)
        self.assertEqual(first,run(list(first.values()),{}))
        self.assertNotIn('eps',saved['facts'])
        bad = copy.deepcopy(saved)
        bad['facts']['income'][1] += 1
        with self.assertRaisesRegex(ValueError,'reconcile'):
            validate(bad,'2026-12-23')
        status = {}
        tags[saved['facts']['income'][0]]['units']['USD'].pop()
        self.assertEqual(len(run([y,t],status)),2)
        self.assertEqual(status['review_q4'],[y['end']])

    def test_recast_comparison_is_explicit(self):
        rows = read(ROOT)
        for cik in (1048911,2082247):
            r = dict(rows[cik,'2026-06-30','Q2'])
            self.assertEqual(r.pop('basis'),'sequential')
            with self.assertRaisesRegex(ValueError,'Prior year'):
                validate(r,'2026-12-23')

    def test_all_pinned_starts_have_two_quarters(self):
        starts = json.loads((ROOT/'data/quarter-starts.json').read_text())
        records = read(ROOT)
        self.assertEqual(len(starts),484)
        # Ten original quarters are stored as curated company profiles.
        curated = {320193, 320187, 63908, 1045810, 1018724, 1652044, 789019, 1046179, 1181412, 1326801}
        for cik,start in starts.items():
            ends = [end for issuer,end,p in records if issuer==int(cik) and p!='FY' and end>=start]
            if int(cik) in curated:
                ends.append(start)
            self.assertGreaterEqual(len(ends),2,cik)
            self.assertEqual(min(ends),start,cik)
