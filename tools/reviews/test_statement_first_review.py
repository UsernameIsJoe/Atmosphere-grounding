#!/usr/bin/env python3
"""Mechanical/routing regressions on actual source texts; not semantic gold."""
import argparse,copy,json,unittest
from pathlib import Path
from statement_first_review import tokens,partition,classify,assemble,route

def get(prefix):return next(r for r in ROWS if r['review_id'].startswith(prefix))
def whole(r):return partition(r,{'segments':[dict(start_token=0,end_token=len(tokens(r['review_text']))-1)]})
def decision(sid='s0',about='setting',kind='environmental_description',ref='r0',relation='source_setting'):
    return dict(statement_id=sid,about=about,claim_kind=kind,referent_id=ref,relation_to_source=relation,subject_span=None,attribution_basis='context_supported' if ref else 'not_setting',assertion_mode='reported_observation',polarity='affirmed',qualifiers=[])
def envelope(*ds):return dict(referents=[],statements=list(ds),links=[])
def split_after(r,quote):
    tt=tokens(r['review_text']);end=r['review_text'].index(quote)+len(quote);k=next(t['id'] for t in tt if t['end']==end)
    return partition(r,{'segments':[dict(start_token=0,end_token=k),dict(start_token=k+1,end_token=len(tt)-1)]})

class Tests(unittest.TestCase):
    def test_full_source_partition_preserved(self):
        r=get('43aff');p=split_after(r,'Plenty of activities');self.assertEqual(p['statements'][0]['evidence']['quote'],'Plenty of activities');self.assertEqual(p['statements'][1]['evidence']['quote'],'and a great staff');self.assertTrue(p['all_source_tokens_accounted'])
    def test_gap_rejected(self):
        r=get('43aff')
        with self.assertRaises(ValueError):partition(r,{'segments':[dict(start_token=1,end_token=len(tokens(r['review_text']))-1)]})
    def test_overlap_rejected(self):
        r=get('43aff')
        with self.assertRaises(ValueError):partition(r,{'segments':[dict(start_token=0,end_token=2),dict(start_token=2,end_token=6)]})
    def test_subject_before_kind_blocks_staff_atmosphere(self):
        r=get('43aff');p=split_after(r,'Plenty of activities');b=envelope(decision(about='activity_use',kind='activity_use'),decision('s1','staff_service','atmosphere_appraisal',None,'not_setting'));c=assemble(r,p,classify(r,p,b));self.assertEqual(len(c['setting_statement_candidates']),1);self.assertEqual(len(c['context_statements']),1)
    def test_mixed_meeting_not_whole_review_rejected(self):
        r=get('273c');p=split_after(r,'Attended a Community meeting here.');b=envelope(decision(about='activity_use',kind='activity_use'),decision('s1','staff_service','service_appraisal',None,'not_setting'));c=assemble(r,p,classify(r,p,b));self.assertIn('Community meeting',c['original_setting_passages'][0]['quote']);self.assertIn('staff',c['context_statements'][0]['source_evidence']['quote'])
    def test_unknown_statement_local_only(self):
        r=get('43aff');p=split_after(r,'Plenty of activities');b=envelope(decision(about='activity_use',kind='activity_use'),decision('s99'));c=assemble(r,p,classify(r,p,b));self.assertTrue(c['original_available']);self.assertEqual(len(c['setting_statement_candidates']),1)
    def test_descriptor_never_gates_play_structure(self):
        r=get('15e8');p=whole(r);c=assemble(r,p,classify(r,p,envelope(decision())));self.assertTrue(c['original_available']);self.assertIn('play structure',c['setting_statement_candidates'][0]['source_evidence']['quote']);self.assertEqual(c['descriptor_mapping_state'],'not_run');self.assertFalse(c['mapping_missing_is_zero'])
    def test_vendors_not_word_list_rejected(self):
        r=get('0e830');p=whole(r);c=assemble(r,p,classify(r,p,envelope(decision())));self.assertTrue(c['linked_available']);self.assertIn('vendors',c['setting_statement_candidates'][0]['source_evidence']['quote'])
    def test_event_appraisal_context_not_setting(self):
        r=get('11f0');p=whole(r);c=assemble(r,p,classify(r,p,envelope(decision(about='event',kind='event_appraisal',ref=None,relation='not_setting'))));self.assertFalse(c['original_available']);self.assertTrue(c['source_preserved']);self.assertEqual(len(c['context_statements']),1)
    def test_recurring_setting_use_retained(self):
        r=get('0aaf');p=whole(r);c=assemble(r,p,classify(r,p,envelope(decision(about='activity_use',kind='activity_use'))));self.assertTrue(c['original_available'])
    def test_failure_preserves_source_but_not_false_eligibility(self):
        r=get('01e2');c=assemble(r,None,None);self.assertEqual(c['source_review_text'],r['review_text']);self.assertFalse(c['original_available'])
    def test_listing_only_is_held(self):
        d=decision();d['attribution_basis']='listing_only';self.assertEqual(route(d),'hold_unresolved')
    def test_general_slogan_cannot_be_setting_emotion(self):
        d=decision(about='general_statement',kind='personal_feeling',ref=None,relation='not_setting');self.assertEqual(route(d),'context_only')
    def test_modality_preserved(self):
        r=get('14f7');p=whole(r);d=decision(about='activity_use',kind='activity_use');d['assertion_mode']='capability_suitability';c=assemble(r,p,classify(r,p,envelope(d)));self.assertEqual(c['setting_statement_candidates'][0]['assertion_mode'],'capability_suitability');self.assertFalse(c['descriptor_candidates'])
    def test_local_link_failure_not_source_loss(self):
        r=get('43aff');p=split_after(r,'Plenty of activities');b=envelope(decision(),decision('s1'));b['links']=[dict(from_statement='s0',to_statement='s1',relation='contrast',evidence_span=dict(start_token=0,end_token=2))];v=classify(r,p,b);self.assertTrue(v['errors']);self.assertEqual(len(assemble(r,p,v)['setting_statement_candidates']),2)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--requests',type=Path,required=True);a,rest=p.parse_known_args();ROWS=[json.loads(l) for l in a.requests.read_text().splitlines()];unittest.main(argv=['tests']+rest)
