#!/usr/bin/env python3
"""Real-output fixtures plus declared duplication/fault injections."""
import argparse,copy,json,unittest
from pathlib import Path
from review_evidence_units import normalize
from atomic_statement_observations import assemble
from commercial_review_refinement import commercial_route,SCHEMA
from jsonschema import Draft202012Validator

def saved(prefix):
    r=next(r for r in REQUESTS if r['review_id'].startswith(prefix));return r,json.loads((RUN/'results'/r['review_id']/'subjects.json').read_text())

class Tests(unittest.TestCase):
    def test_exact_duplicate_merged_with_lineage(self):
        r,v=saved('43aff');v['statements'].append(dict(copy.deepcopy(v['statements'][0]),id='o99'));n,a=normalize(v);self.assertEqual(len(n['statements']),len(v['statements'])-1);self.assertEqual(n['observation_aliases']['o99'],v['statements'][0]['id'])
    def test_distinct_targets_preserved_but_shared(self):
        r,v=saved('0806');n,a=normalize(v);group=next(u for u in n['evidence_units'] if u['quote']=='the prices are good');self.assertEqual(len(group['referent_ids']),2);self.assertTrue(group['shared_across_targets']);self.assertEqual(group['independent_review_count'],1)
    def test_distinct_roles_preserved(self):
        r,v=saved('14ea');n,a=normalize(v);group=next(u for u in n['evidence_units'] if u['quote']=='It was nice walk in the park');self.assertEqual(set(group['claim_kinds']),{'activity_use','personal_feeling'});self.assertTrue(group['shared_across_roles'])
    def test_polarity_not_merged(self):
        r,v=saved('43aff');other=dict(copy.deepcopy(v['statements'][0]),id='o99',polarity='negated');v['statements'].append(other);n,a=normalize(v);self.assertEqual(len(n['statements']),len(v['statements']))
    def test_modality_not_merged(self):
        r,v=saved('43aff');other=dict(copy.deepcopy(v['statements'][0]),id='o99',assertion_mode='hypothetical');v['statements'].append(other);n,a=normalize(v);self.assertEqual(len(n['statements']),len(v['statements']))
    def test_qualifiers_not_merged(self):
        r,v=saved('43aff');other=dict(copy.deepcopy(v['statements'][0]),id='o99',qualifiers=[dict(kind='uncertainty',span=v['statements'][0]['source_evidence'])]);v['statements'].append(other);n,a=normalize(v);self.assertEqual(len(n['statements']),len(v['statements']))
    def test_link_rewritten_after_merge(self):
        r,v=saved('43aff');first=v['statements'][0]['id'];second=v['statements'][1]['id'];v['statements'].append(dict(copy.deepcopy(v['statements'][0]),id='o99'));v['links']=[dict(from_observation='o99',to_observation=second,relation='contrast',evidence_span=v['statements'][0]['source_evidence'],setting_candidate=False)];n,a=normalize(v);self.assertEqual(n['links'][0]['from_observation'],first)
    def test_self_link_from_duplicate_quarantined(self):
        r,v=saved('43aff');first=v['statements'][0]['id'];v['statements'].append(dict(copy.deepcopy(v['statements'][0]),id='o99'));v['links']=[dict(from_observation=first,to_observation='o99',relation='qualifies',evidence_span=v['statements'][0]['source_evidence'],setting_candidate=True)];n,a=normalize(v);self.assertFalse(n['links']);self.assertTrue(any(x['unit']=='self_link_after_exact_merge' for x in a))
    def test_input_not_mutated(self):
        r,v=saved('0806');before=copy.deepcopy(v);normalize(v);self.assertEqual(v,before)
    def test_idempotent_metadata(self):
        r,v=saved('43aff');v['statements'].append(dict(copy.deepcopy(v['statements'][0]),id='o99'));n,a=normalize(v);again,b=normalize(n);self.assertEqual(n,again)
    def test_source_fallback_unchanged(self):
        r,v=saved('0806');part=json.loads((PARTITIONS/'results'/r['review_id']/'partition.json').read_text());n,a=normalize(v);self.assertEqual(assemble(r,part,v)['original_setting_passages'],assemble(r,part,n)['original_setting_passages'])
    def test_commercial_kind_is_context_not_discarded(self):
        r,v=saved('0806');o=copy.deepcopy(v['statements'][0]);o['claim_kind']='commercial_information';self.assertEqual(commercial_route(o),'context_only')
    def test_physical_observation_route_survives(self):
        r,v=saved('15e8');self.assertEqual(commercial_route(v['statements'][0]),'retain_setting_candidate')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);a,rest=p.parse_known_args();RUN=a.run;PARTITIONS=a.partitions;REQUESTS=[json.loads(l) for l in a.requests.read_text().splitlines()];unittest.main(argv=['tests']+rest)
