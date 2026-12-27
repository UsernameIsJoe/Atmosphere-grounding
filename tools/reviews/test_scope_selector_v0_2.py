#!/usr/bin/env python3
"""Six mechanical checks for the post-failure scope-ID adapter, not semantic gold."""
import argparse,copy,json,unittest,sys
from pathlib import Path
from linked_review_v0_2 import scope_from_selections,ContractError,sha,assemble
SAMPLE=None
class SelectorTests(unittest.TestCase):
    def setUp(self):
        d=json.loads(SAMPLE.read_text());row=next(r for rr in d.values() for r in rr if r['source_record_hash'].startswith('b84fb245'))
        t=row['text'];self.r=dict(review_id=row['source_record_hash'],review_sha256=sha(t),review_text=t)
        self.c=[dict(id='p0',evidence=dict(quote=t,start=0,end=len(t)))]
        self.b=dict(passage_decisions=[dict(passage_id='p0',decision='retain',basis='reported_experience',reason='Mechanical fixture only')])
    def get(self):return scope_from_selections(self.r,self.c,self.b)
    def test_1_source_unchanged(self):
        s=self.get();self.assertEqual(s['status'],'valid');self.assertEqual(s['passages'][0]['evidence']['quote'],self.r['review_text'])
    def test_2_exclusion_recorded(self):
        self.b['passage_decisions'][0].update(decision='exclude_unrelated',basis='unrelated_private_or_service');s=self.get();self.assertEqual(s['passages'][0]['decision'],'exclude_unrelated');self.assertFalse(assemble(self.r,s)['original_available'])
    def test_3_unknown_id(self):
        self.b['passage_decisions'][0]['passage_id']='p9'
        with self.assertRaises(ContractError):self.get()
    def test_4_duplicate_id(self):
        self.b['passage_decisions'].append(self.b['passage_decisions'][0])
        with self.assertRaises(ContractError):self.get()
    def test_5_bad_source_candidate(self):
        self.c[0]['evidence']['quote']='CHANGED'
        with self.assertRaises(ContractError):self.get()
    def test_6_original_survives(self):self.assertTrue(assemble(self.r,self.get(),linked_failure='deliberate probe')['original_available'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sample',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args();SAMPLE=a.sample
    r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(SelectorTests));a.receipt.write_text(json.dumps(dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),success=r.wasSuccessful(),scope='Scope-ID adapter only, not semantic decisions'),indent=2)+'\n');sys.exit(0 if r.wasSuccessful() else 1)
