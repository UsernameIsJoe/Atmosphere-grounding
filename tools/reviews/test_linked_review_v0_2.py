#!/usr/bin/env python3
"""Mechanical fixtures on authentic reviews. Not semantic labels or a model test.

Usage: python tools/reviews/test_linked_review_v0_2.py --sample /local/sample.json
"""
import argparse,copy,json,sys,unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from linked_review_v0_2 import ROOT,VERSION,ContractError,sha,wrap,validate_scope,validate_linked,assemble

SAMPLE=None

def q(text,start=0,end=None):return dict(quote=text[start:end],occurrence=None)
def claim(cid,ev,ref='r0',kind='environmental_description'):
    return dict(id=cid,referent_id=ref,kind=kind,evidence=ev,experiencer_evidence=None,qualifiers=[],descriptor_mentions=[])
def ref(rid='r0',relation='source_setting',name=None):
    return dict(id=rid,relation_to_anchor=relation,name_evidence=name,setting_kind='unspecified')

class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=json.loads(SAMPLE.read_text());cls.rows={r['source_record_hash']:r for rr in data.values() for r in rr}
        cls.recipes=json.loads((ROOT/'configs/reviews/linked_review_v0_1_diagnostic_recipes.json').read_text())['cases']
    def setUp(self):
        recipe=self.recipes[0];row=self.rows[recipe['source_record_hash']];text=row['text']
        self.request=dict(review_id=row['source_record_hash'],review_sha256=sha(text),review_text=text)
        self.sb=dict(passages=[dict(id='p0',evidence=q(text),decision='retain',basis='place_description',reason='Structural fixture only')])
        self.scope=validate_scope(self.request,wrap(self.request,self.sb))
        c0,c1=recipe['statement']['claims'][:2]
        a,b=[q(text,c['evidence']['start'],c['evidence']['end']) for c in (c0,c1)]
        self.lb=dict(passage_results=[dict(passage_id='p0',status='extracted',referents=[ref()],claims=[claim('c0',a),claim('c1',b,kind='atmosphere_appraisal')],links=[dict(from_claim='c0',to_claim='c1',type='descriptive_association',evidence=q(text))])])
    def linked(self,body=None):return validate_linked(self.request,self.scope,wrap(self.request,self.lb if body is None else body))
    def assembled(self,body=None):return assemble(self.request,self.scope,self.linked(body))
    def test_01_schemas(self):
        for stage in ('scope','linked'):Draft202012Validator.check_schema(json.loads((ROOT/f'configs/reviews/review_v0_2_{stage}.schema.json').read_text()))
    def test_02_scope_valid(self):self.assertEqual(self.scope['errors'],[])
    def test_03_linked_valid(self):self.assertEqual(self.linked()['errors'],[])
    def test_04_original_without_linked(self):self.assertEqual(assemble(self.request,self.scope)['original_passages'],self.assembled()['original_passages'])
    def test_05_original_after_fatal_linked_error(self):
        e=wrap(self.request,self.lb);e['review_sha256']='0'*64
        with self.assertRaises(ContractError):validate_linked(self.request,self.scope,e)
        self.assertTrue(assemble(self.request,self.scope,linked_failure='bad hash')['original_available'])
    def test_06_invalid_claim_local(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['claims'][0]['evidence']['quote']='NOT IN SOURCE'
        r=self.linked(b);self.assertEqual([c['id'] for c in r['passage_results'][0]['claims']],['c1']);self.assertTrue(assemble(self.request,self.scope,r)['linked_available'])
    def test_07_dangling_link_local(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['links'][0]['to_claim']='c99';r=self.linked(b)
        self.assertEqual(len(r['passage_results'][0]['claims']),2);self.assertFalse(r['passage_results'][0]['links'])
    def test_08_unresolved_link_not_encoded(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['links'][0]['type']='unresolved'
        self.assertFalse(json.loads(self.assembled(b)['linked_statement_texts'][0])['links'])
    def test_09_contrast_preserved(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['links'][0]['type']='contrast'
        self.assertEqual(json.loads(self.assembled(b)['linked_statement_texts'][0])['links'][0]['type'],'contrast')
    def test_10_qualifier_not_spread(self):
        b=copy.deepcopy(self.lb);cs=b['passage_results'][0]['claims'];cs[0]['qualifiers']=[dict(kind='uncertainty',evidence=cs[0]['evidence'])]
        out=json.loads(self.assembled(b)['linked_statement_texts'][0]);self.assertIn('qualifiers',out['claims'][0]);self.assertNotIn('qualifiers',out['claims'][1])
    def test_11_unknown_descriptor_local(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['claims'][0]['descriptor_mentions']=[dict(entity_group='lighting',aspect='presence',condition_evidence=None)]
        r=self.linked(b);self.assertEqual(len(r['passage_results'][0]['claims']),1)
    def test_12_descriptors_pending(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['claims'][0]['descriptor_mentions']=[dict(entity_group='furnishings_amenities',aspect='condition',condition_evidence=None)]
        d=self.assembled(b)['descriptor_candidates'][0];self.assertIsNone(d['catalogue_ref']);self.assertFalse(d['routed_to_location']);self.assertEqual(d['mapping_state'],'pending')
    def test_13_wrong_review(self):
        e=wrap(self.request,self.sb);e['review_id']='wrong'
        with self.assertRaises(ContractError):validate_scope(self.request,e)
    def test_14_wrong_version(self):
        e=wrap(self.request,self.sb);e['codebook_version']='linked-reviews-0.1.0'
        with self.assertRaises(ContractError):validate_scope(self.request,e)
    def test_15_input_hash(self):
        r=copy.deepcopy(self.request);r['review_text']+='!'
        with self.assertRaises(ContractError):validate_scope(r,wrap(self.request,self.sb))
    def test_16_hold_scope(self):
        b=copy.deepcopy(self.sb);b['passages'][0].update(decision='hold_unresolved',basis='unresolved_target_or_meaning')
        self.assertFalse(assemble(self.request,validate_scope(self.request,wrap(self.request,b)))['original_available'])
    def test_17_exclude_scope(self):
        b=copy.deepcopy(self.sb);b['passages'][0].update(decision='exclude_unrelated',basis='unrelated_private_or_service')
        self.assertFalse(assemble(self.request,validate_scope(self.request,wrap(self.request,b)))['original_available'])
    def test_18_overlap_not_double_counted(self):
        b=copy.deepcopy(self.sb);b['passages'].append(dict(b['passages'][0],id='p1'));r=validate_scope(self.request,wrap(self.request,b));self.assertFalse(r['passages']);self.assertTrue(r['errors'])
    def test_19_missing_coverage_visible(self):
        b=copy.deepcopy(self.sb);b['passages'][0]['evidence']=q(self.request['review_text'],0,5)
        r=validate_scope(self.request,wrap(self.request,b));self.assertGreater(r['unaccounted_nonspace_characters'],0);self.assertTrue(r['passages'])
    def test_20_duplicate_claims_quarantined(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['claims'][1]['id']='c0';self.assertFalse(self.linked(b)['passage_results'][0]['claims'])
    def test_21_unresolved_ref_local(self):
        b=copy.deepcopy(self.lb);p=b['passage_results'][0];p['referents'].append(ref('r1','unresolved'));p['claims'][1]['referent_id']='r1'
        out=self.assembled(b);self.assertTrue(out['original_available']);self.assertTrue(out['linked_available']);self.assertEqual(len(json.loads(out['linked_statement_texts'][0])['claims']),1)
    def test_22_other_ref_not_dropped_or_routed(self):
        recipe=next(r for r in self.recipes if r['case']=='comparison_other_target_kept');row=self.rows[recipe['source_record_hash']];t=row['text'];r=dict(review_id=row['source_record_hash'],review_text=t,review_sha256=sha(t))
        sc=validate_scope(r,wrap(r,dict(passages=[dict(id='p0',evidence=q(t),decision='retain',basis='mixed_context',reason='Structural fixture only')])))
        old=recipe['statement'];name=old['referents'][1]['name_evidence'];c=old['claims'][2]['evidence']
        body=dict(passage_results=[dict(passage_id='p0',status='extracted',referents=[ref('r1','other_named_setting',q(t,name['start'],name['end']))],claims=[claim('c0',q(t,c['start'],c['end']),'r1')],links=[])])
        body['passage_results'][0]['claims'][0]['descriptor_mentions']=[dict(entity_group='people',aspect='amount',condition_evidence=None)]
        out=assemble(r,sc,validate_linked(r,sc,wrap(r,body)));self.assertTrue(out['linked_available']);self.assertEqual(out['descriptor_candidates'][0]['relation_to_anchor'],'other_named_setting');self.assertFalse(out['descriptor_candidates'][0]['routed_to_location'])
    def test_23_no_training_admission(self):self.assertFalse(self.assembled()['training_admitted'])
    def test_24_no_identity_in_model_frame(self):self.assertNotIn(self.request['review_id'],self.assembled()['linked_statement_texts'][0])
    def test_25_renumbering_invariance(self):
        b=copy.deepcopy(self.lb);p=b['passage_results'][0];p['referents'][0]['id']='r8'
        for i,c in enumerate(p['claims']):c['id']=f'c{i+7}';c['referent_id']='r8'
        p['links'][0].update(from_claim='c7',to_claim='c8')
        self.assertEqual(self.assembled()['linked_statement_texts'],self.assembled(b)['linked_statement_texts'])
    def test_26_local_scope_failure_keeps_clear(self):
        t=self.request['review_text'];b=copy.deepcopy(self.sb);b['passages'][0]['evidence']=q(t,0,5);b['passages'].append(dict(id='p1',evidence=dict(quote='MISSING',occurrence=None),decision='retain',basis='place_description',reason='Fault injection'))
        r=validate_scope(self.request,wrap(self.request,b));self.assertEqual(len(assemble(self.request,r)['original_passages']),1)
    def test_27_case_mismatch_quote(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['claims'][0]['evidence']['quote']='CLEAN';self.assertEqual(len(self.linked(b)['passage_results'][0]['claims']),1)
    def test_28_unapproved_score_rejected(self):
        b=copy.deepcopy(self.lb);b['passage_results'][0]['claims'][0]['emotion_score']=0.9;self.assertEqual(len(self.linked(b)['passage_results'][0]['claims']),1)
    def test_29_empty_linked_does_not_remove_source(self):
        r=self.linked(dict(passage_results=[]));self.assertTrue(r['errors']);self.assertTrue(assemble(self.request,self.scope,r)['original_available'])
    def test_30_no_supported_claim_missing_not_neutral(self):
        b=dict(passage_results=[dict(passage_id='p0',status='no_supported_claim',referents=[],claims=[],links=[])])
        out=self.assembled(b);self.assertTrue(out['original_available']);self.assertFalse(out['linked_available']);self.assertNotIn('emotion',out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sample',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args();SAMPLE=a.sample
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(ContractTests);result=unittest.TextTestRunner(verbosity=1).run(suite)
    receipt=dict(codebook_version=VERSION,tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),success=result.wasSuccessful(),sample_sha256=sha(SAMPLE.read_text()),scope='Mechanical fixtures and deliberate fault injections on authentic source text; not model outputs, semantic gold or natural-review transformations')
    a.receipt.parent.mkdir(parents=True,exist_ok=True);a.receipt.write_text(json.dumps(receipt,indent=2)+'\n');sys.exit(0 if result.wasSuccessful() else 1)
