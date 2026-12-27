#!/usr/bin/env python3
"""Prepare/ingest real Ollama calls for the v0.2 two-stage diagnostic protocol.

Preparation and ingestion are local; the transport harness sends frozen JSON
payloads to Ollama separately. Never imports fixture responses into model prompts.
"""
import argparse,copy,json,time,hashlib
from pathlib import Path
from jsonschema import Draft202012Validator
from linked_review_v0_2 import ROOT,VERSION,ContractError,load_requests,wrap,validate_scope,validate_linked,assemble,sha


def prepare(requests_path,stage,output,model='qwen3:8b'):
    requests=load_requests(requests_path);schema_path=ROOT/f'configs/reviews/review_v0_2_{stage}.schema.json'
    schema=json.loads(schema_path.read_text());prompt_path=ROOT/f'prompts/reviews/review_v0_2_{stage}.txt'
    prompt=prompt_path.read_text();output.mkdir(parents=True,exist_ok=True);calls=[];skips=[]
    for request in requests:
        rid=request['review_id'];user=dict(review_text=request['review_text'],source_anchor=request['source_anchor'])
        if stage=='linked':
            scope_path=output/'results'/rid/'scope.json'
            if not scope_path.exists():skips.append(dict(review_id=rid,reason='no_valid_scope_result'));continue
            scope=json.loads(scope_path.read_text());retained=[p for p in scope['passages'] if p['decision']=='retain']
            if not retained:skips.append(dict(review_id=rid,reason='no_retained_scope_passage'));continue
            user['retained_passages']=[dict(passage_id=p['id'],text=p['evidence']['quote']) for p in retained]
        payload=dict(model=model,messages=[dict(role='system',content=prompt+'\nOUTPUT SCHEMA:\n'+json.dumps(schema,separators=(',',':'))),dict(role='user',content=json.dumps(user,ensure_ascii=False))],format=schema,stream=False,think=False,keep_alive='20m',options=dict(temperature=0,seed=42,num_ctx=16384,num_predict=1536 if stage=='scope' else 4096))
        calls.append(dict(review_id=rid,request=payload))
    batch=dict(codebook_version=VERSION,stage=stage,model=model,calls=calls,skips=skips,no_retry=True)
    (output/(stage+'_batch.json')).write_text(json.dumps(batch,ensure_ascii=False))
    if calls:
        base=copy.deepcopy(calls[0]['request']);base['messages']=base['messages'][:1]
        compact=dict(stage=stage,base_request=base,cases=[dict(review_id=c['review_id'],user_content=c['request']['messages'][1]['content']) for c in calls])
        (output/(stage+'_compact.json')).write_text(json.dumps(compact))
    manifest=dict(codebook_version=VERSION,stage=stage,calls=len(calls),skips=skips,model=model,source_requests_sha256=hashlib.sha256(requests_path.read_bytes()).hexdigest(),schema_sha256=sha(schema_path.read_text()),prompt_sha256=sha(prompt),payloads_sha256=hashlib.sha256((output/(stage+'_batch.json')).read_bytes()).hexdigest(),options=dict(temperature=0,seed=42,num_ctx=16384,num_predict=1536 if stage=='scope' else 4096),think=False)
    (output/(stage+'_manifest.json')).write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest


def ingest(requests_path,stage,rawpath,output):
    requests={r['review_id']:r for r in load_requests(requests_path)}
    records=[json.loads(l) for l in rawpath.read_text().splitlines() if l.strip()];receipts=[]
    for record in records:
        rid=record['review_id'];request=requests[rid];dest=output/'results'/rid;dest.mkdir(parents=True,exist_ok=True)
        (dest/(stage+'_transport.json')).write_text(json.dumps(record,indent=2)+'\n')
        receipt=dict(review_id=rid,stage=stage,transport_error=record.get('transport_error'),raw_sha256=sha(json.dumps(record,sort_keys=True)),schema_valid=False,contract_status='failure')
        raw=record.get('ollama_response') or {};receipt['metadata']={k:raw.get(k) for k in ['model','created_at','done','done_reason','prompt_eval_count','eval_count','total_duration','load_duration','eval_duration']}
        compiled=None;failure=None
        try:
            if record.get('transport_error'):raise ContractError('transport_error')
            if raw.get('done') is not True or raw.get('done_reason')=='length':raise ContractError('unfinished_or_truncated_response')
            body=json.loads(raw.get('message',{}).get('content',''))
            schema=json.loads((ROOT/f'configs/reviews/review_v0_2_{stage}.schema.json').read_text())
            receipt['schema_valid']=Draft202012Validator(schema).is_valid(body)
            envelope=wrap(request,body)
            if stage=='scope':compiled=validate_scope(request,envelope)
            else:
                scope=json.loads((dest/'scope.json').read_text());compiled=validate_linked(request,scope,envelope)
            receipt['contract_status']=compiled['status'];receipt['errors']=compiled['errors']
            (dest/(stage+'.json')).write_text(json.dumps(compiled,indent=2)+'\n')
        except (ContractError,ValueError,TypeError,KeyError) as exc:
            failure=str(exc);receipt['failure']=failure
        if stage=='linked':
            scope=json.loads((dest/'scope.json').read_text());candidate=assemble(request,scope,compiled,failure)
            (dest/'candidate_inputs.json').write_text(json.dumps(candidate,indent=2)+'\n')
        receipts.append(receipt)
    (output/(stage+'_receipts.json')).write_text(json.dumps(receipts,indent=2)+'\n')
    return receipts


def report(output):
    summaries={}
    for stage in ['scope','linked']:
        path=output/(stage+'_receipts.json')
        if not path.exists():continue
        r=json.loads(path.read_text());summaries[stage]=dict(calls=len(r),schema_valid=sum(x['schema_valid'] for x in r),contract_valid=sum(x['contract_status']=='valid' for x in r),partial=sum(x['contract_status']=='partial' for x in r),failed=sum(x['contract_status']=='failure' for x in r),generated_tokens=sum(x['metadata'].get('eval_count') or 0 for x in r),prompt_tokens_range=[min(x['metadata'].get('prompt_eval_count') or 0 for x in r),max(x['metadata'].get('prompt_eval_count') or 0 for x in r)])
    rows=[]
    for dest in sorted((output/'results').iterdir()):
        if not dest.is_dir():continue
        scope_path=dest/'scope.json';candidate_path=dest/'candidate_inputs.json'
        scope=json.loads(scope_path.read_text()) if scope_path.exists() else None
        candidate=json.loads(candidate_path.read_text()) if candidate_path.exists() else None
        rows.append(dict(review_id=dest.name,scope_status=scope['status'] if scope else 'failure',retained_passages=sum(p['decision']=='retain' for p in scope['passages']) if scope else 0,excluded_passages=sum(p['decision']=='exclude_unrelated' for p in scope['passages']) if scope else 0,held_passages=sum(p['decision']=='hold_unresolved' for p in scope['passages']) if scope else 0,original_available=candidate['original_available'] if candidate else bool(scope and any(p['decision']=='retain' for p in scope['passages'])),linked_available=candidate['linked_available'] if candidate else False,linked_frames=len(candidate['linked_statement_texts']) if candidate else 0,descriptor_candidates=len(candidate['descriptor_candidates']) if candidate else 0))
    result=dict(codebook_version=VERSION,stages=summaries,reviews=rows,semantic_accuracy='not_measured_no_independent_gold',training_admitted=0)
    (output/'summary.json').write_text(json.dumps(result,indent=2)+'\n');return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['prepare','ingest','report']);p.add_argument('--requests',type=Path);p.add_argument('--stage',choices=['scope','linked']);p.add_argument('--raw',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--model',default='qwen3:8b');a=p.parse_args()
    if a.action=='prepare':r=prepare(a.requests,a.stage,a.output,a.model)
    elif a.action=='ingest':r=ingest(a.requests,a.stage,a.raw,a.output);r=[dict(review_id=x['review_id'],status=x['contract_status'],errors=len(x.get('errors',[]))) for x in r]
    else:r=report(a.output);r=dict(stages=r['stages'],reviews=len(r['reviews']),semantic_accuracy=r['semantic_accuracy'])
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
