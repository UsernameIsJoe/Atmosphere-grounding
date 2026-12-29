#!/usr/bin/env python3
"""Real human-audit fixtures and explicit interface faults; no model inference."""
import argparse,copy,hashlib,json,unittest,tempfile,time,contextlib,io
from unittest.mock import patch
from pathlib import Path
from jsonschema import Draft202012Validator
from review_abc import VERSION,SCHEMA,audit_fingerprint,units_from_audit,units_from_observations,compile_labels,assemble,downstream_input,model_input
from evaluate_review_abc import evaluate

def fixture(number):
    r=next(r for r in AUDIT['records'] if r['review_number']==number);units=units_from_audit(r);body=dict(decisions=[dict(unit_id=o['segment_id'],label=o['human_label']) for o in r['human_audited_segments']]);return r,units,body
def prediction_pack():return dict(codebook_version=VERSION,reference_fingerprint=audit_fingerprint(AUDIT),predictions=[dict(review_id=r['review_id'],output=dict(decisions=[dict(unit_id=o['segment_id'],label=o['human_label']) for o in r['human_audited_segments']])) for r in AUDIT['records']])

class Tests(unittest.TestCase):
    def test_all_human_labels_roundtrip_not_semantic_accuracy(self):
        count=0
        for r in AUDIT['records']:
            rr,u,b=fixture(r['review_number']);v=compile_labels(rr,u,b);self.assertEqual(v['status'],'valid');self.assertEqual([x['label'] for x in v['units']],[o['human_label'] for o in rr['human_audited_segments']]);self.assertEqual(assemble(rr,v)['source_review_text'],rr['review_text']);count+=len(u)
        self.assertEqual(count,73)
    def test_schema_has_only_three_semantic_labels(self):
        Draft202012Validator.check_schema(SCHEMA);r,u,b=fixture(1);self.assertTrue(Draft202012Validator(SCHEMA).is_valid(b));b['decisions'][0]['confidence']=.9;self.assertFalse(Draft202012Validator(SCHEMA).is_valid(b))
    def test_general_staff_not_forced_to_context(self):
        r,u,b=fixture(2);c=assemble(r,compile_labels(r,u,b));self.assertEqual(len(c['useful_units']),2)
    def test_other_place_kept_as_context(self):
        r,u,b=fixture(5);c=assemble(r,compile_labels(r,u,b));self.assertTrue(any(x['unit_id']=='5c' for x in c['context_units']));self.assertFalse(any(x['unit_id']=='5c' for x in c['useful_units']))
    def test_B_support_remains_for_A(self):
        r,u,b=fixture(14);v=compile_labels(r,u,b);payload=downstream_input(r,v);self.assertEqual(payload['support_units'][0]['unit_id'],'14a');self.assertEqual(payload['useful_units'][0]['unit_id'],'14b');self.assertEqual(payload['review_text'],r['review_text']);self.assertFalse(payload['target_identity_verified'])
    def test_C_is_preserved_not_deleted(self):
        r,u,b=fixture(32);c=assemble(r,compile_labels(r,u,b));self.assertEqual(len(c['noncontributing_units']),2);self.assertFalse(c['eligible_for_linked_processing']);self.assertEqual(c['full_review_context'],r['review_text'])
    def test_missing_label_is_not_C(self):
        r,u,b=fixture(1);b['decisions'].pop();v=compile_labels(r,u,b);self.assertIsNone(v['units'][1]['label']);self.assertEqual(v['units'][1]['route'],'technical_hold');self.assertEqual(v['status'],'partial')
    def test_duplicate_conflicting_predictions_stay_pending(self):
        r,u,b=fixture(1);b['decisions'].append(dict(unit_id='1a',label='C'));v=compile_labels(r,u,b);self.assertIsNone(v['units'][0]['label']);self.assertEqual(v['units'][1]['label'],'A')
    def test_unknown_id_does_not_assign_known_unit(self):
        r,u,b=fixture(1);b['decisions'][0]['unit_id']='o99';v=compile_labels(r,u,b);self.assertIsNone(v['units'][0]['label']);self.assertTrue(v['errors'])
    def test_malformed_response_does_not_make_all_C(self):
        r,u,b=fixture(1);v=compile_labels(r,u,None);self.assertEqual(v['status'],'failure');self.assertTrue(all(x['label'] is None for x in v['units']));self.assertEqual(len(assemble(r,v)['pending_units']),2)
    def test_source_hash_and_quote_tampering_rejected(self):
        r,u,b=fixture(1);rr=copy.deepcopy(r);rr['review_text']+='x'
        with self.assertRaisesRegex(ValueError,'source_hash'):compile_labels(rr,u,b)
        bad=copy.deepcopy(u);bad[0]['quote']='rewritten'
        with self.assertRaisesRegex(ValueError,'source_quote'):compile_labels(r,bad,b)
    def test_exact_double_space_source_preserved(self):
        r,u,b=fixture(12);self.assertIn('community  center',u[0]['quote']);self.assertEqual(compile_labels(r,u,b)['status'],'valid')
    def test_payload_does_not_leak_human_labels_or_legacy_kinds(self):
        r,u,b=fixture(1);payload=model_input(r,u);self.assertTrue(all(set(x)=={'unit_id','quote'} for x in payload['units']));self.assertNotIn('human_label',json.dumps(payload))
    def test_legacy_observation_adapter_preserves_metadata(self):
        r,u,b=fixture(1);e=u[0];old=dict(statements=[dict(id='o0',statement_id='s0',source_evidence=dict(start=e['start'],end=e['end'],quote=e['quote']),claim_kind='service_appraisal',route='context_only')]);before=copy.deepcopy(old);units=units_from_observations(r,old);v=compile_labels(r,units,dict(decisions=[dict(unit_id='o0',label='A')]));self.assertEqual(v['units'][0]['route'],'useful');self.assertEqual(v['units'][0]['existing_observation']['route'],'context_only');self.assertEqual(old,before)
    def test_overlapping_units_do_not_duplicate_original_passages(self):
        r,u,b=fixture(1);units=[u[0],dict(u[0],unit_id='extra')];v=compile_labels(r,units,dict(decisions=[dict(unit_id=x['unit_id'],label='A') for x in units]));self.assertEqual(len(assemble(r,v)['original_useful_passages']),1)
    def test_evaluator_wrong_A_and_pending_visible(self):
        p=prediction_pack();p['predictions'][0]['output']['decisions'][0]['label']='C';p['predictions'][1]['output']['decisions'].pop();result=evaluate(AUDIT,p);self.assertEqual(result['human_reference_agreement']['correct'],71);self.assertEqual(result['technical_pending'],1);self.assertEqual(result['confusion_matrix'][0][2],1);self.assertEqual(result['confusion_matrix'][0][3],1)
    def test_old_codebook_scores_cannot_be_reused(self):
        p=prediction_pack();p['codebook_version']='statement-first-0.3.4'
        with self.assertRaisesRegex(ValueError,'prediction_codebook'):evaluate(AUDIT,p)
    def test_changed_reference_invalidates_pack(self):
        p=prediction_pack();p['reference_fingerprint']='old'
        with self.assertRaisesRegex(ValueError,'fingerprint'):evaluate(AUDIT,p)
    def test_duplicate_review_prediction_not_silently_scored(self):
        p=prediction_pack();p['predictions'].append(copy.deepcopy(p['predictions'][0]));result=evaluate(AUDIT,p);self.assertEqual(result['technical_pending'],2);self.assertTrue(result['pack_errors'])
    def test_preparer_does_not_send_reference_labels(self):
        from prepare_review_abc import prepare
        with tempfile.TemporaryDirectory() as d:
            cfg=prepare(REFERENCE,PROMPT,Path(d)/'packet');rows=list(map(json.loads,(Path(d)/'packet/requests.jsonl').read_text().splitlines()));self.assertEqual(len(rows),32);self.assertEqual(sum(len(x['input']['units']) for x in rows),73);self.assertTrue(all(set(u)=={'unit_id','quote'} for x in rows for u in x['input']['units']));self.assertNotIn('human_label',json.dumps(rows));self.assertEqual(cfg['reference_fingerprint'],audit_fingerprint(AUDIT))
    def test_runner_transport_harness_not_model_quality(self):
        import run_review_abc as runner
        from prepare_review_abc import prepare
        calls=[]
        with tempfile.TemporaryDirectory() as d:
            packet=Path(d)/'packet';cfg=prepare(REFERENCE,PROMPT,packet)
            def api(path,data=None,timeout=180):
                if path=='tags':return dict(models=[dict(name=cfg['model'],digest=cfg['digest'])])
                if path in ['version','generate']:return {}
                source=json.loads(data['messages'][1]['content']);calls.append(source['review_id']);return dict(done=True,done_reason='stop',message=dict(content=json.dumps(dict(decisions=[dict(unit_id=u['unit_id'],label='C') for u in source['units']]))))
            with patch.object(runner,'api',side_effect=api),patch.object(runner.subprocess,'run'),contextlib.redirect_stdout(io.StringIO()):runner.run(packet,Path(d)/'output',time.time()+7200)
            self.assertEqual(len(calls),32);self.assertEqual(json.loads((Path(d)/'output/COMPLETE.json').read_text())['calls'],32)
    def test_transport_failure_stops_and_keeps_source_pending(self):
        import run_review_abc as runner
        from prepare_review_abc import prepare
        calls=[]
        with tempfile.TemporaryDirectory() as d:
            packet=Path(d)/'packet';cfg=prepare(REFERENCE,PROMPT,packet)
            def api(path,data=None,timeout=180):
                if path=='tags':return dict(models=[dict(name=cfg['model'],digest=cfg['digest'])])
                if path=='version':return {}
                calls.append(path);raise TimeoutError('timed out')
            with patch.object(runner,'api',side_effect=api),patch.object(runner.subprocess,'run'),contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(RuntimeError,'Transport failure'):runner.run(packet,Path(d)/'output',time.time()+7200)
            self.assertEqual(calls,['chat']);candidate=json.loads(next((Path(d)/'output/results').glob('*/candidate_inputs.json')).read_text());self.assertTrue(candidate['source_preserved']);self.assertTrue(candidate['pending_units']);self.assertFalse(candidate['noncontributing_units']);self.assertFalse((Path(d)/'output/COMPLETE.json').exists())

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reference',type=Path,required=True);a,rest=p.parse_known_args();REFERENCE=a.reference;PROMPT=Path(__file__).resolve().parents[2]/'prompts/reviews/review_abc_v1.txt';AUDIT=json.loads(a.reference.read_text());unittest.main(argv=['tests']+rest)
