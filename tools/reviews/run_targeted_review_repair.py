#!/usr/bin/env python3
"""One frozen 27B experiment: 8 regressions + paired16 additional reviews.

Prompt-only effects are separated from guard-only effects on the same outputs.
All prompts/schemas/selection are frozen before any call; maximum80 live calls.
"""
import argparse,copy,datetime,hashlib,json,subprocess,time
from pathlib import Path
from paired_review_recovery import api,call,adapted_linked,ANCHOR,EXPECTED
from linked_review_v0_2 import ContractError,scope_from_selections,assemble,load_requests
from targeted_review_repair import REVISION,revised_protocol,guard_linked,ENTITY_TERMS
from jsonschema import ValidationError

MODEL='qwen3.8:27b'

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def freeze(baseline_path,fresh,regression,out):
    if len(fresh)!=16 or len(regression)!=8:raise ValueError('Frozen scope requires16 additional and8 regression reviews')
    if {r['review_id'] for r in fresh}&{r['review_id'] for r in regression}:raise ValueError('Additional/regression overlap')
    baseline=json.loads(baseline_path.read_text());revised=revised_protocol(baseline)
    out.mkdir(parents=True,exist_ok=True)
    for arm,p in [('baseline',baseline),('revised',revised)]:
        file=out/(arm+'_protocol.json')
        if file.exists():assert json.loads(file.read_text())==p,'Frozen payload changed'
        else:file.write_text(json.dumps(p,indent=2)+'\n')
    manifest=dict(revision=REVISION,model=MODEL,expected_digest=EXPECTED[MODEL],fresh_ids=[r['review_id'] for r in fresh],regression_ids=[r['review_id'] for r in regression],
        comparison='8 revised regression cases against cached prior baseline;16 additional reviews with live baseline and revised prompts, case order interleaved. Guard/no-guard replay on both arms. Same schema/model/options.',
        max_calls=80,max_gpu_seconds=7200,max_gpu_usd=2,no_inference_retry=True,
        semantic_reference='Assistant diagnostics and limited explicit lexical admission rules, not independent human gold',
        guard_limit='Necessary lexical conditions only; may withhold valid synonyms, miss semantic errors or admit a wrong relation. Unmatched is unknown, not absent.',
        guard_entity_terms=ENTITY_TERMS,baseline_protocol_sha256=digest(out/'baseline_protocol.json'),revised_protocol_sha256=digest(out/'revised_protocol.json'),
        stop_rule='One repair cycle. No prompt changes after freeze; no capacity search. Report remaining errors and use narrowed components with original fallback, or withhold linked branch if local isolation/fallback fails.',
        checks_before_inference='12 regression/fault-injection checks passed, including meaningful preservation controls; not12 independent semantic examples.')
    p=out/'run_plan.json'
    if p.exists():assert json.loads(p.read_text())==manifest,'Frozen run plan changed'
    else:p.write_text(json.dumps(manifest,indent=2)+'\n')
    return baseline,revised

def process(r,arm,partition,protocol,out,deadline):
    root=out/partition/arm;root.mkdir(parents=True,exist_ok=True);dest=root/r['review_id'];dest.mkdir(exist_ok=False)
    record=dict(review_id=r['review_id'],arm=arm,partition=partition,scope_status='failure',linked_status='skipped',original_available=False,linked_available=False,guarded_linked_available=False,claims_before=0,claims_after=0,maps_before=0,maps_after=0)
    scope=None;linked=None
    user=dict(review_text=r['review_text'],source_anchor=r['source_anchor'],passage_candidates=[dict(passage_id='p0',text=r['review_text'])])
    try:
        body=call(MODEL,'scope',user,protocol,root,r['review_id'],deadline)
        candidates=[dict(id='p0',evidence=dict(start=0,end=len(r['review_text']),quote=r['review_text']))]
        scope=scope_from_selections(r,candidates,body);record['scope_status']=scope['status'];record['scope_errors']=scope['errors'];(dest/'scope.json').write_text(json.dumps(scope,indent=2)+'\n')
    except (ValueError,KeyError,TypeError,ValidationError,ContractError) as e:record['scope_failure']=str(e)
    if scope:
        record['scope_decisions']=[p['decision'] for p in scope['passages']]
        record['original_available']=any(p['decision']=='retain' for p in scope['passages'])
    if record['original_available']:
        record['linked_status']='failure'
        user=dict(review_text=r['review_text'],source_anchor=r['source_anchor'],supplied_referents=[ANCHOR],retained_passages=[dict(passage_id=p['id'],text=p['evidence']['quote']) for p in scope['passages'] if p['decision']=='retain'])
        try:
            body=call(MODEL,'linked',user,protocol,root,r['review_id'],deadline)
            linked=adapted_linked(r,scope,body);record['linked_status']=linked['status'];record['linked_errors']=linked['errors'];(dest/'linked.json').write_text(json.dumps(linked,indent=2)+'\n')
        except (ValueError,KeyError,TypeError,ValidationError,ContractError) as e:record['linked_failure']=str(e)
        candidate=assemble(r,scope,linked,record.get('linked_failure'));record['linked_available']=candidate['linked_available'];(dest/'candidate_inputs.json').write_text(json.dumps(candidate,indent=2)+'\n')
        if linked:
            guarded,audit=guard_linked(r,linked);gc=assemble(r,scope,guarded,record.get('linked_failure'))
            assert candidate['original_passages']==gc['original_passages'],'Guard altered original fallback'
            record.update(guarded_linked_available=gc['linked_available'],claims_before=sum(len(p['claims']) for p in linked['passage_results']),claims_after=sum(len(p['claims']) for p in guarded['passage_results']),maps_before=len(candidate['descriptor_candidates']),maps_after=len(gc['descriptor_candidates']),quarantine_count=len(audit))
            for name,value in [('guarded_linked',guarded),('guarded_candidate_inputs',gc),('quarantine',audit)]: (dest/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n')
    (dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    return record

def run(a):
    fresh=load_requests(a.fresh);reg=load_requests(a.regression);b,n=freeze(a.baseline_protocol,fresh,reg,a.output)
    if list(a.output.glob('*/**/raw.jsonl')):raise ValueError('Refusing to repeat an existing live run')
    subprocess.run(['ollama','pull',MODEL],check=True,timeout=900)
    tag=next(t for t in api('tags')['models'] if t['name']==MODEL);show=api('show',dict(model=MODEL));(a.output/'runtime.json').write_text(json.dumps(dict(version=api('version'),tag=tag,show=show),indent=2)+'\n')
    if tag['digest']!=EXPECTED[MODEL]:raise RuntimeError('Model digest changed')
    rows=[]
    regression_to_run=[] if a.action=='run-fresh' else reg
    (a.output/'stage_manifest.json').write_text(json.dumps(dict(action=a.action,regression_to_run=len(regression_to_run),additional_reviews=len(fresh),max_calls=64 if a.action=='run-fresh' else 80,requires_explicit_additional_review_transfer_approval=True),indent=2)+'\n')
    for r in regression_to_run:
        rows.append(process(r,'revised','regression',n,a.output,a.deadline));(a.output/'outcomes.json').write_text(json.dumps(rows,indent=2)+'\n')
    for i,r in enumerate(fresh):
        # Fixed alternating arm order controls systematic cold/cache ordering.
        order=[('baseline',b),('revised',n)] if i%2==0 else [('revised',n),('baseline',b)]
        for arm,protocol in order:
            rows.append(process(r,arm,'fresh',protocol,a.output,a.deadline));(a.output/'outcomes.json').write_text(json.dumps(rows,indent=2)+'\n')
    api('generate',dict(model=MODEL,keep_alive=0));calls=sum(len(p.read_text().splitlines()) for p in a.output.glob('*/**/raw.jsonl'));assert calls<=80
    (a.output/'COMPLETE.json').write_text(json.dumps(dict(completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),calls=calls,regression_reviews=len(regression_to_run),fresh_reviews=16,output_rows=len(rows)))+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run','run-fresh']);p.add_argument('--fresh',type=Path,required=True);p.add_argument('--regression',type=Path,required=True);p.add_argument('--baseline-protocol',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float);a=p.parse_args()
    if a.action=='freeze':freeze(a.baseline_protocol,load_requests(a.fresh),load_requests(a.regression),a.output);print('Frozen8 regression + paired16 additional; maximum80 calls')
    else:run(a)
