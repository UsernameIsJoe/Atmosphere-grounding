#!/usr/bin/env python3
"""New interface checks use an authentic retained review, never synthetic reviews."""
import argparse,copy,json,tempfile,unittest
from pathlib import Path
from jsonschema import Draft202012Validator,ValidationError
from paired_review_recovery import ANCHOR,adapted_linked,schemas,freeze
from linked_review_v0_2 import scope_from_selections

class Checks(unittest.TestCase):
    def setUp(self):
        self.r=ROWS[0];t=self.r['review_text']
        self.scope=scope_from_selections(self.r,[dict(id='p0',evidence=dict(start=0,end=len(t),quote=t))],
            {'passage_decisions':[dict(passage_id='p0',decision='retain',basis='mixed_context',reason='Interface test on authentic source')]})
        self.body={'passage_results':[dict(passage_id='p0',status='extracted',referents=[],
            claims=[dict(id='c0',referent_id='r0',kind='environmental_description',
                         evidence=dict(quote=t,occurrence=None),experiencer_evidence=None,
                         qualifiers=[],descriptor_mentions=[])],links=[])]}
    def test_host_anchor_resolves(self):
        result=adapted_linked(self.r,self.scope,self.body)
        self.assertEqual(result['status'],'valid')
        self.assertEqual(result['passage_results'][0]['referents'][0],ANCHOR)
    def test_model_cannot_replace_anchor(self):
        self.body['passage_results'][0]['referents']=[ANCHOR]
        with self.assertRaises(ValidationError):adapted_linked(self.r,self.scope,self.body)
    def test_missing_target_is_quarantined(self):
        self.body['passage_results'][0]['claims'][0]['referent_id']='r9'
        result=adapted_linked(self.r,self.scope,self.body)
        self.assertEqual(result['status'],'partial')
        self.assertTrue(any(e['error']=='dangling_claim_referent' for e in result['errors']))
    def test_alternative_cannot_impersonate_source(self):
        self.body['passage_results'][0]['referents']=[dict(ANCHOR,id='r1')]
        with self.assertRaises(ValidationError):adapted_linked(self.r,self.scope,self.body)
    def test_invented_alternative_quote_quarantined(self):
        self.body['passage_results'][0]['referents']=[dict(ANCHOR,id='r1',relation_to_anchor='other_named_setting',name_evidence=dict(quote='__absent_source_quote__',occurrence=None))]
        self.body['passage_results'][0]['claims'][0]['referent_id']='r1'
        self.assertEqual(adapted_linked(self.r,self.scope,self.body)['status'],'partial')
    def test_models_receive_schema_field_definitions(self):
        with tempfile.TemporaryDirectory() as folder:
            protocol=freeze(ROWS,Path(folder))
        for stage in ['scope','linked']:
            self.assertIn('OUTPUT SCHEMA',protocol['prompts'][stage])
            supplied=json.loads(protocol['prompts'][stage].split('OUTPUT SCHEMA (field meanings and required JSON structure):\n')[1])
            self.assertEqual(supplied,protocol['schemas'][stage])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--requests',type=Path,required=True);a,rest=p.parse_known_args()
    ROWS=[json.loads(l) for l in a.requests.read_text().splitlines() if l.strip()]
    unittest.main(argv=['checks']+rest)
