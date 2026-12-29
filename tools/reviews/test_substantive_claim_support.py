#!/usr/bin/env python3
"""Real-source fixtures with explicit support annotations and span faults."""
import argparse,copy,json,unittest
from pathlib import Path
from substantive_claim_support import classify,assemble
from statement_first_review import tokens

def fixture(prefix):
    rec=next(r for r in RAW if r['review_id'].startswith(prefix));r=ROWS[rec['review_id']];p=json.loads((PARTS/'results'/r['review_id']/'partition.json').read_text());b=json.loads(rec['ollama_response']['message']['content'])
    for o in b['observations']:o['claim_support']=dict(kind='unresolved' if o['claim_kind']=='environmental_description' else 'not_required',span=None)
    return r,p,b
def ev(r,quote):
    a=r['review_text'].index(quote);z=a+len(quote);tt=tokens(r['review_text']);return dict(start_token=next(t['id'] for t in tt if t['start']==a),end_token=next(t['id'] for t in tt if t['end']==z))
def compiled(r,p,b):return classify(r,p,b)[0]

class Tests(unittest.TestCase):
    def test_appraisal_extension_held(self):
        r,p,b=fixture('13124');o=next(o for o in b['observations'] if o['referent_id']=='r2');o['claim_support']=dict(kind='appraisal_only',span=ev(r,'iconic'));v=compiled(r,p,b);self.assertEqual(next(x for x in v['statements'] if x['id']==o['id'])['route'],'hold_unresolved')
    def test_target_name_not_its_own_feature(self):
        r,p,b=fixture('13124');o=next(o for o in b['observations'] if o['referent_id']=='r2');o['claim_support']=dict(kind='physical_feature',span=ev(r,'West PhillyA'));v=compiled(r,p,b);self.assertEqual(next(x for x in v['statements'] if x['id']==o['id'])['referent_admission_state'],'support_overlaps_target_name')
    def test_play_structure_retained(self):
        r,p,b=fixture('15e8');o=next(o for o in b['observations'] if o['claim_kind']=='environmental_description');o['claim_support']=dict(kind='physical_feature',span=ev(r,'play structure'));v=compiled(r,p,b);self.assertEqual(next(x for x in v['statements'] if x['id']==o['id'])['route'],'retain_setting_candidate')
    def test_comparison_place_feature_retained(self):
        r,p,b=fixture('c7c8');o=next(o for o in b['observations'] if o['referent_id']=='r1' and o['claim_kind']=='environmental_description');o['claim_support']=dict(kind='physical_feature',span=ev(r,'2 play areas'));v=compiled(r,p,b);self.assertEqual(next(x for x in v['statements'] if x['id']==o['id'])['route'],'retain_setting_candidate')
    def test_adjectival_condition_not_blacklisted(self):
        r,p,b=fixture('c7c8');rng=ev(r,'empty');o=next(o for o in b['observations'] if o['claim_kind']=='environmental_description' and o['evidence_span']['start_token']<=rng['start_token']<=o['evidence_span']['end_token']);o['claim_support']=dict(kind='physical_condition',span=rng);v=compiled(r,p,b);self.assertEqual(next(x for x in v['statements'] if x['id']==o['id'])['route'],'retain_setting_candidate')
    def test_bad_support_span_local_hold_and_partial(self):
        r,p,b=fixture('15e8');o=next(o for o in b['observations'] if o['claim_kind']=='environmental_description');o['claim_support']=dict(kind='physical_feature',span=dict(start_token=999,end_token=999));v=compiled(r,p,b);self.assertEqual(v['status'],'partial');self.assertEqual(next(x for x in v['statements'] if x['id']==o['id'])['route'],'hold_unresolved')
    def test_feelings_do_not_require_physical_feature(self):
        r,p,b=fixture('14f7');v=compiled(r,p,b);self.assertTrue(any(x['claim_kind']=='personal_feeling' and x['route']=='retain_setting_candidate' for x in v['statements']))
    def test_no_input_or_source_loss(self):
        r,p,b=fixture('13124');before=copy.deepcopy(b);v=compiled(r,p,b);self.assertEqual(b,before);self.assertEqual(len(v['statements']),len(b['observations']));self.assertEqual(assemble(r,p,v)['source_review_text'],r['review_text'])
    def test_new_hold_invalidates_incident_setting_link(self):
        r,p,b=fixture('c7c8');x=next(o for o in b['observations'] if o['referent_id']=='r1' and o['claim_kind']=='environmental_description');y=next(o for o in b['observations'] if o['claim_kind']=='atmosphere_appraisal' and o['referent_id']=='r0');b['links']=[dict(from_observation=x['id'],to_observation=y['id'],relation='comparison',evidence_span=dict(start_token=min(x['evidence_span']['start_token'],y['evidence_span']['start_token']),end_token=max(x['evidence_span']['end_token'],y['evidence_span']['end_token'])))];v=compiled(r,p,b);self.assertEqual(len(v['links']),1);self.assertFalse(v['links'][0]['setting_candidate']);self.assertFalse(assemble(r,p,v)['relationship_candidates'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cached',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);a,rest=p.parse_known_args();PARTS=a.partitions;ROWS={r['review_id']:r for r in map(json.loads,a.requests.read_text().splitlines())};RAW=list(map(json.loads,(a.cached/'raw.jsonl').read_text().splitlines()));unittest.main(argv=['tests']+rest)
