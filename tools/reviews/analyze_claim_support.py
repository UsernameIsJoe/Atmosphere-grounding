#!/usr/bin/env python3
"""Frozen source-unit eligibility audit; agreement is not independent accuracy."""
import argparse,json,hashlib,collections
from pathlib import Path
from substantive_claim_support import classify,assemble
from statement_first_review import tokens
from analyze_prompt_refinement import checks

def load(p):return json.loads(p.read_text())
def prediction(c,u):
    tt=[t for t in tokens(c['source_review_text']) if u['start']<=t['start']<t['end']<=u['end']];assert tt
    allobs=c['setting_statement_candidates']+c['context_statements']+c['held_statements']
    def covered(records):return all(any(o['source_evidence']['start']<=t['start']<t['end']<=o['source_evidence']['end'] for o in records) for t in tt)
    if not covered(allobs):return 'unmapped'
    return 'retain' if covered(c['setting_statement_candidates']) else 'not_retain'

def analyze(a):
    cfg=load(a.run/'protocol.json');ref=load(a.reference);assert hashlib.sha256(a.reference.read_bytes()).hexdigest()==cfg['reference_sha256'];requests={r['review_id']:r for r in map(json.loads,a.requests.read_text().splitlines())};cs={};replay=0
    for rec in map(json.loads,(a.run/'raw.jsonl').read_text().splitlines()):
        rid=rec['review_id'];r=requests[rid];pp=a.partitions/'results'/rid/'partition.json';assert hashlib.sha256(pp.read_bytes()).hexdigest()==cfg['partition_hashes'][rid];p=load(pp);dest=a.run/'results'/rid;c=load(dest/'candidate_inputs.json');assert c['source_review_text']==r['review_text'];cs[rid]=c
        if 'error' not in rec:
            v,audit=classify(r,p,json.loads(rec['ollama_response']['message']['content']));replay+=v!=load(dest/'subjects.json');replay+=audit!=load(dest/'audit.json');replay+=assemble(r,p,v)!=c
    results={};details=[];held_ids=set(cfg['revision_selection']['revision_withheld_ids'])
    for subset in ['known_repair','revision_withheld']:
        selected=[u for u in ref['units'] if u['subset']==subset];matrices={name:[[0,0,0],[0,0,0]] for name in ['cached_control','candidate']};correct=collections.Counter();gained=[];lost=[];unchanged_wrong=[]
        for i,u in enumerate(selected):
            rid=u['review_id'];expect='retain' if u['expected_setting_eligibility'] else 'not_retain';oldroot=a.withheld_control if rid in held_ids else a.known_control;old=load(oldroot/'results'/rid/'candidate_inputs.json');new=cs[rid];preds=dict(cached_control=prediction(old,u),candidate=prediction(new,u))
            for name,pred in preds.items():matrices[name][int(not u['expected_setting_eligibility'])][['retain','not_retain','unmapped'].index(pred)]+=1;correct[name]+=pred==expect
            identity=dict(review_id=rid,start=u['start'],end=u['end']);before=preds['cached_control']==expect;after=preds['candidate']==expect
            if after and not before:gained.append(identity)
            elif before and not after:lost.append(identity)
            elif not after:unchanged_wrong.append(identity)
            details.append(dict(**identity,subset=subset,expected=expect,**preds))
        results[subset]=dict(reviews=len({u['review_id'] for u in selected}),reference_units=len(selected),correct=dict(correct),matrix_rows=['reference_retain','reference_not_retain'],matrix_columns=['predicted_retain','predicted_not_retain','unmapped'],matrices=matrices,gained=gained,lost=lost,unchanged_wrong=unchanged_wrong)
    outcomes=load(a.run/'outcomes.json');knownchecks=checks({rid:c for rid,c in cs.items() if rid not in held_ids});amb=next(c for rid,c in cs.items() if rid.startswith('13124'));knownchecks['ambiguous_review_no_setting_admission']=not amb['setting_statement_candidates']
    old,new=results['known_repair'],results['revision_withheld'];warning='No evidence of reference-unit regressions in either small subset' if not old['lost'] and not new['lost'] else 'Regressions observed; do not promote without inspection'
    if old['gained'] and new['lost']:warning='Overfitting warning: known-case gain accompanied by revision-withheld regressions'
    elif old['gained'] and not new['gained']:warning='Improvement confined to known reference units; transfer gain not demonstrated'
    result=dict(completed=(a.run/'COMPLETE.json').exists(),calls=len(outcomes),schema_valid=sum(r['schema_valid'] for r in outcomes),full_contracts=sum(r['subject_status']=='valid' for r in outcomes),source_preserved=len(cs),replay_mismatches=replay,subsets=results,known_development_checks=knownchecks,overfitting_monitor=warning,units=details,
        limitations='Assistant reference agreement, not verified semantic accuracy. All reviews previously exposed; revision-withheld only from latest method design. Small correlated source units, eight reviews/subset; controls use different versions across subsets. No statistical significance or generalization claim. Unmapped units count against agreement, not as correct negative predictions.')
    a.output.mkdir(parents=True,exist_ok=True);(a.output/'metrics.json').write_text(json.dumps(result,indent=2)+'\n');assert replay==0;return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ['run','reference','requests','partitions','known-control','withheld-control','output']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();print(json.dumps(analyze(a),indent=2))
