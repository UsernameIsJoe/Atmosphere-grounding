#!/usr/bin/env python3
"""Actual source-span routing fixtures; no synthetic reviews or semantic gold."""
import argparse,copy,json,unittest
from pathlib import Path
from statement_first_review import partition,tokens
from atomic_statement_observations import classify,assemble

def get(prefix):return next(r for r in ROWS if r['review_id'].startswith(prefix))
def ev(r,quote):
    tt=tokens(r['review_text']);a=r['review_text'].index(quote);b=a+len(quote);return dict(start_token=next(t['id'] for t in tt if t['start']==a),end_token=next(t['id'] for t in tt if t['end']==b))
def whole(r):return partition(r,{'segments':[dict(start_token=0,end_token=len(tokens(r['review_text']))-1)]})
def obs(r,oid,quote,about='setting',kind='environmental_description',ref='r0',relation='source_setting'):
    return dict(id=oid,statement_id='s0',evidence_span=ev(r,quote),about=about,claim_kind=kind,referent_id=ref,relation_to_source=relation,subject_span=None,attribution_basis='context_supported' if ref else 'not_setting',assertion_mode='reported_observation',polarity='affirmed',qualifiers=[])
def body(*observations):return dict(referents=[],statement_status=[dict(statement_id='s0',status='analyzed')],observations=list(observations),links=[])

class Tests(unittest.TestCase):
    def test_vendor_presence_and_appraisal_can_coexist(self):
        r=get('0e830');p=whole(r);b=body(obs(r,'o0','all the vendors are there'),obs(r,'o1','which is nice',about='event',kind='event_appraisal',ref=None,relation='not_setting'));c=assemble(r,p,classify(r,p,b));self.assertEqual(len(c['setting_statement_candidates']),1);self.assertEqual(len(c['context_statements']),1);self.assertIn('vendors',c['original_setting_passages'][0]['quote'])
    def test_multiple_places_inside_one_parent(self):
        r=get('c7c8');p=whole(r);b=body(obs(r,'o0','Clark park a few blocks down does have 2 play areas',ref='r1',relation='other_named_setting'),obs(r,'o1','this one is a great option',kind='atmosphere_appraisal'));b['referents']=[dict(id='r1',relation='other_named_setting',name_span=ev(r,'Clark park'))];c=assemble(r,p,classify(r,p,b));self.assertEqual({x['referent_id'] for x in c['setting_statement_candidates']},{'r0','r1'})
    def test_staff_context_does_not_erase_activity_same_parent(self):
        r=get('43aff');p=whole(r);b=body(obs(r,'o0','Plenty of activities',about='activity_use',kind='activity_use'),obs(r,'o1','a great staff',about='staff_service',kind='service_appraisal',ref=None,relation='not_setting'));c=assemble(r,p,classify(r,p,b));self.assertTrue(c['original_available']);self.assertEqual(len(c['context_statements']),1)
    def test_overlap_does_not_duplicate_original_route(self):
        r=get('43aff');p=whole(r);b=body(obs(r,'o0','Plenty of activities'),obs(r,'o1','activities'));c=assemble(r,p,classify(r,p,b));self.assertEqual(len(c['original_setting_passages']),1)
    def test_unknown_ref_quarantines_only_one_observation(self):
        r=get('43aff');p=whole(r);b=body(obs(r,'o0','Plenty of activities'),obs(r,'o1','a great staff',ref='r9'));v=classify(r,p,b);self.assertEqual(len(v['statements']),1);self.assertTrue(v['errors'])
    def test_mapping_not_required_for_play_structure(self):
        r=get('15e8');p=whole(r);b=body(obs(r,'o0','It has a play structure'));c=assemble(r,p,classify(r,p,b));self.assertTrue(c['original_available']);self.assertEqual(c['descriptor_mapping_state'],'not_run')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--requests',type=Path,required=True);a,rest=p.parse_known_args();ROWS=[json.loads(l) for l in a.requests.read_text().splitlines()];unittest.main(argv=['tests']+rest)
