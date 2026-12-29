#!/usr/bin/env python3
"""Frozen sixteen-call claim-support development test; existing approved texts only."""
import argparse,datetime,hashlib,json,os,subprocess,time
from pathlib import Path
from jsonschema import Draft202012Validator
from substantive_claim_support import SCHEMA,INSTRUCTION,classify,assemble,VERSION
from statement_first_review import tokens
from run_statement_first_review import api,MODEL,DIGEST

PREFIXES=['13124','273c','15e8','0e830','11f0','00b5','14f7','c7c8']
def dump(p,v):p.write_text(json.dumps(v,indent=2)+'\n')

def freeze(a):
    rows=list(map(json.loads,a.requests.read_text().splitlines()));assert len(rows)==16
    assert all(sum(r['review_id'].startswith(p) for r in rows)==1 for p in PREFIXES)
    prior=json.loads(a.previous_protocol.read_text());prompt=next(x['prompt'] for x in prior['arms'] if x['name']=='sharp_examples_off')+INSTRUCTION
    cfg=dict(version=VERSION,model=MODEL,digest=DIGEST,schema=SCHEMA,prompt=prompt,think=False,options=dict(temperature=0,seed=42,num_ctx=16384,num_predict=4096),request_hashes={r['review_id']:r['review_sha256'] for r in rows},partition_hashes={r['review_id']:hashlib.sha256((a.partitions/'results'/r['review_id']/'partition.json').read_bytes()).hexdigest() for r in rows},max_calls=16,partition_calls=0,max_gpu_usd=2,max_seconds=7200,no_retry=True,no_midrun_tuning=True,development_only=True,
        sample='Eight known development reviews plus eight revision-withheld reviews. All previously exposed; comparison c7c8 also in-prompt. No independent accuracy claim.',
        expected='Ambiguous fragment targets held; preserve meeting/staff, play structure, vendors, event/context, slogan, capability and genuine named-place/time comparison. Verify reduced schema, source preservation and local contracts. Report changed interpretations, not just same-span checks.',
        baseline='Eight saved live 0.3.4 controls for known cases; saved sharper/off controls for revision-withheld cases. Control versions differ across subsets; compare each case only against its own control.')
    cfg['revision_selection']=json.loads((a.requests.parent/'selection.json').read_text())
    cfg['reference_sha256']=hashlib.sha256((a.requests.parent/'reference.json').read_bytes()).hexdigest()
    cfg['method_freeze']=json.loads((a.requests.parent/'method_freeze.json').read_text())
    assert hashlib.sha256(Path(__file__).with_name('substantive_claim_support.py').read_bytes()).hexdigest()==cfg['method_freeze']['method_sha256']
    a.output.mkdir(parents=True,exist_ok=True);p=a.output/'protocol.json'
    if p.exists():assert json.loads(p.read_text())==cfg
    else:dump(p,cfg)
    return cfg,rows

def run(a):
    cfg,rows=freeze(a);assert not(a.output/'STARTED.json').exists();dump(a.output/'STARTED.json',dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),deadline=a.deadline))
    subprocess.run(['ollama','pull',MODEL],check=True,timeout=900);tag=next(t for t in api('tags')['models'] if t['name']==MODEL);assert tag['digest']==DIGEST
    dump(a.output/'runtime.json',dict(version=api('version'),tag=tag,show=api('show',dict(model=MODEL))))
    outcomes=[]
    for r in rows:
        if time.time()+360>a.deadline:raise RuntimeError('Deadline reserve reached')
        rid=r['review_id'];part=json.loads((a.partitions/'results'/rid/'partition.json').read_text());dest=a.output/'results'/rid;dest.mkdir(parents=True,exist_ok=False)
        assert hashlib.sha256(r['review_text'].encode()).hexdigest()==r['review_sha256']
        user=dict(review_text=r['review_text'],source_anchor=r['source_anchor'],supplied_referents=[dict(id='r0',relation='source_setting')],token_table=[dict(id=t['id'],text=t['text']) for t in tokens(r['review_text'])],statements=part['statements'])
        payload=dict(model=MODEL,messages=[dict(role='system',content=cfg['prompt']+'\nOUTPUT SCHEMA:\n'+json.dumps(SCHEMA,separators=(',',':'))),dict(role='user',content=json.dumps(user,ensure_ascii=False))],format=SCHEMA,stream=False,think=False,keep_alive='10m',options=cfg['options'])
        rec=dict(review_id=rid,payload=payload,started_at=datetime.datetime.now(datetime.timezone.utc).isoformat());start=time.monotonic();v=None;row=dict(review_id=rid,subject_status='failure',schema_valid=False)
        try:
            response=api('chat',payload,timeout=240);rec['ollama_response']=response
            if not response.get('done') or response.get('done_reason')=='length':raise ValueError('unfinished_or_truncated')
            body=json.loads(response['message']['content']);row['schema_valid']=Draft202012Validator(SCHEMA).is_valid(body);v,audit=classify(r,part,body);dump(dest/'subjects.json',v);dump(dest/'audit.json',audit);row.update(subject_status=v['status'],errors=v['errors'])
        except Exception as exc:rec['error']=repr(exc);row['failure']=repr(exc)
        rec['seconds']=time.monotonic()-start
        with (a.output/'raw.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n');f.flush();os.fsync(f.fileno())
        c=assemble(r,part,v);assert c['source_review_text']==r['review_text'];dump(dest/'candidate_inputs.json',c);row.update(seconds=rec['seconds'],setting=len(c['setting_statement_candidates']),context=len(c['context_statements']),held=len(c['held_statements']));outcomes.append(row);dump(a.output/'outcomes.json',outcomes);print(rid[:12],round(rec['seconds'],2),row['subject_status'],flush=True)
        if 'error' in rec and ('timed out' in rec['error'].lower() or 'urlerror' in rec['error'].lower()):raise RuntimeError('Transport failed; no retry')
    api('generate',dict(model=MODEL,keep_alive=0));dump(a.output/'COMPLETE.json',dict(calls=len(outcomes),completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run']);p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);p.add_argument('--previous-protocol',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float);a=p.parse_args()
    if a.action=='freeze':freeze(a);print('Frozen sixteen-call test, no repartitioning or decision model')
    else:run(a)
