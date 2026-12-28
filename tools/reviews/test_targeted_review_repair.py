#!/usr/bin/env python3
"""Real-output regression checks and local fault injections, not semantic gold."""
import argparse,copy,json,unittest
from pathlib import Path
from targeted_review_repair import guard_linked,revised_protocol
from linked_review_v0_2 import assemble

class Tests(unittest.TestCase):
    def old(self,prefix):
        r=next(r for r in REQUESTS if r['review_id'].startswith(prefix));p=RUN/'qwen3.8_27b'/r['review_id']
        return r,json.loads((p/'scope.json').read_text()),json.loads((p/'linked.json').read_text())
    def guarded(self,prefix):
        r,s,l=self.old(prefix);g,a=guard_linked(r,l);return r,s,l,g,a
    def test_dogs_mapping_removed_but_statement_and_time_preserved(self):
        r,s,l,g,a=self.guarded('06d4da8d45c8');self.assertTrue(any(x['reason']=='animal_subject_is_not_people' for x in a));self.assertEqual(len(g['passage_results'][0]['claims']),len(l['passage_results'][0]['claims']));self.assertEqual(g['passage_results'][0]['claims'][1]['qualifiers'],l['passage_results'][0]['claims'][1]['qualifiers'])
    def test_event_appraisal_quarantined(self):
        r,s,l,g,a=self.guarded('11f0ae38da36');self.assertTrue(any(x['reason']=='event_subject_without_setting_support' for x in a));self.assertFalse(assemble(r,s,g)['linked_available']);self.assertTrue(assemble(r,s,g)['original_available'])
    def test_slogan_only_local_claim_quarantined(self):
        r,s,l,g,a=self.guarded('00b548ef93fc');self.assertEqual(len(g['passage_results'][0]['claims']),len(l['passage_results'][0]['claims'])-1);self.assertTrue(assemble(r,s,g)['linked_available'])
    def test_unstated_field_material_unmapped(self):
        r,s,l,g,a=self.guarded('bd6866945c73');self.assertTrue(any(x['reason']=='no_explicit_entity_anchor_in_claim' for x in a));self.assertEqual(g['passage_results'][0]['claims'][1]['descriptor_mentions'],[])
    def test_explicit_grass_mapping_survives(self):
        r,s,l,g,a=self.guarded('bd6866945c73');c=next(c for c in g['passage_results'][0]['claims'] if 'grass' in c['evidence']['quote']);self.assertEqual(c['descriptor_mentions'][0]['entity_group'],'vegetation')
    def test_absent_facility_mapping_survives(self):
        r,s,l,g,a=self.guarded('bd6866945c73');c=next(c for c in g['passage_results'][0]['claims'] if c['evidence']['quote']=='no bathroom');self.assertEqual(c['descriptor_mentions'][0]['entity_group'],'furnishings_amenities');self.assertTrue(c['qualifiers'])
    def test_bins_uncertainty_survives(self):
        r,s,l,g,a=self.guarded('147b61d13fab');self.assertEqual(g,l|{'admission_revision':g['admission_revision']});self.assertFalse(a)
    def test_named_other_place_and_local_qualifiers_survive(self):
        r,s,l,g,a=self.guarded('c7c82359f1b6');self.assertEqual(g,l|{'admission_revision':g['admission_revision']});self.assertFalse(a)
    def test_direct_place_appraisal_survives_without_descriptors(self):
        r,s,l,g,a=self.guarded('01e2b485b130');self.assertEqual(len(g['passage_results'][0]['claims']),2);self.assertFalse(a)
    def test_source_not_mutated_and_original_fallback_identical(self):
        r,s,l=self.old('00b548ef93fc');before=copy.deepcopy(l);g,a=guard_linked(r,l);self.assertEqual(l,before);self.assertEqual(assemble(r,s,l)['original_passages'],assemble(r,s,g)['original_passages'])
    def test_supported_people_mapping_not_blanket_blocked(self):
        r,s,l=self.old('b84fb24533c9');c=l['passage_results'][0]['claims'][0];c['evidence']=dict(quote='Kids were at play',start=r['review_text'].index('Kids were at play'),end=r['review_text'].index('Kids were at play')+len('Kids were at play'));c['descriptor_mentions']=[dict(entity_group='people',aspect='presence',condition_evidence=None)];g,a=guard_linked(r,l);self.assertEqual(g['passage_results'][0]['claims'][0]['descriptor_mentions'][0]['entity_group'],'people')
    def test_prompt_schema_unchanged_and_visible(self):
        b=json.loads((RUN/'frozen_protocol.json').read_text());n=revised_protocol(b);self.assertEqual(n['schemas'],b['schemas']);self.assertEqual(n['options'],b['options']);self.assertEqual(n['think'],b['think']);self.assertTrue(all('OUTPUT SCHEMA' in n['prompts'][s] for s in ['scope','linked']))
    def test_contextual_event_use_appraisal_not_blanket_removed(self):
        r,s,l,g,a=self.guarded('b84fb24533c9');old=next(c for p in l['passage_results'] for c in p['claims'] if 'popular choice' in c['evidence']['quote']);self.assertTrue(any(c['evidence']==old['evidence'] for p in g['passage_results'] for c in p['claims']))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);a,rest=p.parse_known_args();RUN=a.run;REQUESTS=[json.loads(l) for l in a.requests.read_text().splitlines()];unittest.main(argv=['tests']+rest)
