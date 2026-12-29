#!/usr/bin/env python3
"""Saved real responses, preservation controls and explicit interface faults."""
import argparse,copy,json,unittest
from pathlib import Path
from jsonschema import ValidationError
from referent_consistency import adapt_legacy,classify,assemble,SCHEMA

def fixture(prefix,arm='sharp_examples_off'):
    rec=next(r for r in RAW[arm] if r['review_id'].startswith(prefix));r=ROWS[rec['review_id']];part=json.loads((PARTS/'results'/r['review_id']/'partition.json').read_text());return r,part,json.loads(rec['ollama_response']['message']['content'])

class Tests(unittest.TestCase):
    def test_name_only_fragments_held(self):
        r,p,b=fixture('13124');v,a=classify(r,p,adapt_legacy(b));names=[o for o in v['statements'] if o['referent_id'] in ['r1','r2']];self.assertEqual(len(names),2);self.assertTrue(all(o['route']=='hold_unresolved' for o in names));self.assertEqual(sum(x['unit']=='held_name_only_description' for x in a),2)
    def test_full_source_and_other_claims_preserved(self):
        r,p,b=fixture('13124');v,a=classify(r,p,adapt_legacy(b));c=assemble(r,p,v);self.assertEqual(c['source_review_text'],r['review_text']);self.assertEqual(len(v['statements']),len(b['observations']));self.assertEqual(len(c['held_statements']),5);self.assertFalse(c['original_available'])
    def test_named_place_with_feature_retained(self):
        r,p,b=fixture('c7c8','commercial');v,a=classify(r,p,adapt_legacy(b));self.assertTrue(any(o['relation_to_source']=='other_named_setting' and 'play areas' in o['source_evidence']['quote'] and o['route']=='retain_setting_candidate' for o in v['statements']))
    def test_name_only_guard_not_a_noun_blacklist(self):
        r,p,b=fixture('15e8');v,a=classify(r,p,adapt_legacy(b));self.assertTrue(any('play structure' in o['source_evidence']['quote'] and o['route']=='retain_setting_candidate' for o in v['statements']));self.assertFalse(any(x['unit']=='held_name_only_description' for x in a))
    def test_relation_derived_from_canonical_ref(self):
        r,p,b=fixture('15e8','commercial');v,a=classify(r,p,adapt_legacy(b));self.assertEqual(v['status'],'valid');self.assertTrue(all(o['relation_to_source']=='source_setting' for o in v['statements'] if o['referent_id']=='r0'))
    def test_legacy_input_not_mutated(self):
        r,p,b=fixture('13124');old=copy.deepcopy(b);classify(r,p,adapt_legacy(b));self.assertEqual(b,old)
    def test_new_schema_rejects_redundant_relation(self):
        r,p,b=fixture('15e8')
        with self.assertRaises(ValidationError):classify(r,p,b)
    def test_unknown_referent_not_resolved_to_source(self):
        r,p,b=fixture('15e8');b=adapt_legacy(b);b['observations'][0]['referent_id']='r99';v,a=classify(r,p,b);self.assertTrue(any(e['reason']=='referent_relation_mismatch' for e in v['errors']));self.assertFalse(any(o['id']==b['observations'][0]['id'] for o in v['statements']))
    def test_held_endpoints_cannot_keep_setting_link(self):
        r,p,b=fixture('13124');b=adapt_legacy(b);x,y=b['observations'][1:3];b['links']=[dict(from_observation=x['id'],to_observation=y['id'],relation='comparison',evidence_span=dict(start_token=min(x['evidence_span']['start_token'],y['evidence_span']['start_token']),end_token=max(x['evidence_span']['end_token'],y['evidence_span']['end_token'])))];v,a=classify(r,p,b);self.assertEqual(len(v['links']),1);self.assertFalse(v['links'][0]['setting_candidate']);self.assertFalse(assemble(r,p,v)['relationship_candidates'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cached',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);a,rest=p.parse_known_args();PARTS=a.partitions;ROWS={r['review_id']:r for r in map(json.loads,a.requests.read_text().splitlines())};RAW={arm:list(map(json.loads,(a.cached/arm/'raw.jsonl').read_text().splitlines())) for arm in ['commercial','sharp_examples_off']};unittest.main(argv=['tests']+rest)
