import copy
from datetime import date
import json
import os
from pathlib import Path
from unittest.mock import patch
import unittest
from cds.database import connect
from cds.history import read,validate
from cds.etl import extract
from cds.refresh import annotate

ROOT = Path(__file__).resolve().parents[1]


class EditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = read(ROOT)
        cls.nvda = cls.records[1045810,'2026-10-25','Q3']

    def test_coverage(self):
        scan=json.loads((ROOT/'data/coverage-2026-12-23.json').read_text())
        self.assertEqual({str(k[0]) for k in self.records},set(scan['issuers']))
        self.assertEqual(scan['checked'],484)
        self.assertTrue(all(x['added'] for x in scan['issuers'].values()))
        self.assertGreaterEqual(len(self.records),scan['added'])

    def test_reject_bad_periods_currencies_and_sources(self):
        for override in ({'currency':'EUR'}, {'url':'javascript:abc'}, {'end':'2025-10-25'},
                         {'start':'2026-01-25'}, {'fy':2022}, {'date':'2099-01-01'}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                validate({**self.nvda,**override},date.today().isoformat())

    def test_bad_amounts(self):
        for v in [False,None,float('nan'),float('inf'),-1,0]:
            r=copy.deepcopy(self.nvda)
            r['facts']['revenue'][1]=v
            with self.assertRaises(ValueError):
                validate(r,date.today().isoformat())

    def test_postgres_required(self):
        with patch.dict(os.environ,{'CDS_DATABASE_URL':''}),self.assertRaisesRegex(ValueError,'PostgreSQL'):
            connect()

    def test_quarter_is_not_year_to_date(self):
        common=dict(fy=2027,fp='Q3',form='10-Q',filed='2026-12-09',accn='0001045810-26-000101')
        facts=[dict(common,start=s,end=e,val=v) for s,e,v in [
            ('2026-07-27','2026-10-25',20),('2025-07-28','2025-10-26',10),
            ('2026-01-26','2026-10-25',50)]]
        doc={'cik':1045810,'facts':{'us-gaap':{k:{'units':{'USD':facts}} for k in ('Revenues','NetIncomeLoss')}}}
        self.assertFalse(extract(doc,'2026-07-26','2026-12-08'))
        self.assertEqual(extract(doc,'2026-07-26','2026-12-10')[0]['facts']['income'][1:],[20,10])
        facts.append(dict(facts[0],val=21))
        self.assertFalse(extract(doc,'2026-07-26','2026-12-10'))

    def test_ambiguous_announcement_uses_filing_date(self):
        r=dict(self.nvda)
        r.pop('announcement')
        event=dict(form='8-K',items='2.02',reportDate='2026-11-17',filingDate='2026-11-17',accessionNumber='x')
        annotate(r,[event,event])
        self.assertNotIn('announcement',r)

    def test_period_specific_evidence(self):
        self.assertEqual(self.nvda['facts']['revenue'][1],115844000000)
        self.assertEqual(self.nvda['fy'],2027)
        self.assertEqual(self.records[320187,'2026-11-30','Q2']['facts']['income'][1],543000000)
        self.assertEqual(self.records[1046179,'2026-09-30','Q3']['currency'],'TWD')
