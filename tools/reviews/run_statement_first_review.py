#!/usr/bin/env python3
"""Frozen two-call statement-first diagnostic on the32 already-approved reviews."""
import argparse,copy,datetime,hashlib,json,os,subprocess,time,urllib.request
from pathlib import Path
from jsonschema import Draft202012Validator,ValidationError
from statement_first_review import VERSION,SEGMENT_SCHEMA,SUBJECT_SCHEMA,SEGMENT_PROMPT,SUBJECT_PROMPT,tokens,partition,classify,assemble

MODEL='qwen3.8:27b'
DIGEST='aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813'

def api(path,data=None,timeout=180):
    req=urllib.request.Request('http://127.0.0.1:11434/api/'+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as response:return json.load(response)

def freeze(requests,selection,out):
    out.mkdir(parents=True,exist_ok=True)
    cfg=dict(version=VERSION,model=MODEL,digest=DIGEST,schemas={'partition':SEGMENT_SCHEMA,'subject':SUBJECT_SCHEMA},prompts={'partition':SEGMENT_PROMPT,'subject':SUBJECT_PROMPT},options=dict(temperature=0,seed=42,num_ctx=16384),think=False)
    cfg['prompts']={k:v+'\nOUTPUT SCHEMA:\n'+json.dumps(cfg['schemas'][k],separators=(',',':')) for k,v in cfg['prompts'].items()}
    plan=dict(version=VERSION,request_ids=[r['review_id'] for r in requests],request_hashes=[r['review_sha256'] for r in requests],development_ids=selection['review_ids'],
        sample='32 previously approved/exposed reviews;16 named diagnostic cases then16 remaining follow-through cases. No independent semantic gold.',
        max_calls=64,max_seconds=7200,max_gpu_usd=2,no_inference_retry=True,no_prompt_tuning_between_subsets=True,
        hypothesis='Statement source partition before subject decisions prevents whole mixed-review loss; explicit subject routing separates service/event praise from setting appraisal; optional mapping cannot remove a useful statement.',
        expected_checks='Known codebook regression observations are evaluator-only and never included as source-specific prompt examples. Test meeting use, staff isolation, valid play structure/vendors preservation, other-place/time conditions and modality.',
        mapping_test='No descriptor mapping run. Preservation of useful statements is tested; descriptor correctness is NOT established.',
        scope='New authorized structural test supersedes earlier premature baseline-only pivot. No full60, embeddings or training.')
    for name,value in [('protocol',cfg),('run_plan',plan)]:
        p=out/(name+'.json')
        if p.exists():assert json.loads(p.read_text())==value,'Frozen '+name+' changed'
        else:p.write_text(json.dumps(value,indent=2)+'\n')
    return cfg

def call(stage,user,cfg,out,rid,subset,deadline):
    if time.time()+190>deadline:raise RuntimeError('Execution deadline reserve reached')
    payload=dict(model=MODEL,messages=[dict(role='system',content=cfg['prompts'][stage]),dict(role='user',content=json.dumps(user,ensure_ascii=False))],format=cfg['schemas'][stage],stream=False,think=False,keep_alive='5m',options=dict(cfg['options'],num_predict=1536 if stage=='partition' else 4096))
    record=dict(stage=stage,review_id=rid,subset=subset,payload=payload,started_at=datetime.datetime.now(datetime.timezone.utc).isoformat());start=time.monotonic()
    try:record['ollama_response']=api('chat',payload)
    except Exception as exc:record['transport_error']=repr(exc)
    record['seconds']=time.monotonic()-start
    with (out/'raw.jsonl').open('a') as f:f.write(json.dumps(record)+'\n');f.flush();os.fsync(f.fileno())
    print(subset,stage,rid[:12],round(record['seconds'],2),'ERROR' if 'transport_error' in record else 'returned',flush=True)
    if 'transport_error' in record:raise RuntimeError(record['transport_error'])
    raw=record['ollama_response']
    if raw.get('done') is not True or raw.get('done_reason')=='length':raise ValueError('unfinished_or_truncated')
    body=json.loads(raw['message']['content']);record['schema_valid']=Draft202012Validator(cfg['schemas'][stage]).is_valid(body)
    return body,record['schema_valid']

def run(a,requests,selection):
    cfg=freeze(requests,selection,a.output)
    if (a.output/'raw.jsonl').exists():raise ValueError('Refusing inference overwrite')
    subprocess.run(['ollama','pull',MODEL],check=True,timeout=900)
    tag=next(t for t in api('tags')['models'] if t['name']==MODEL)
    if tag['digest']!=DIGEST:raise RuntimeError('Model digest mismatch')
    (a.output/'runtime.json').write_text(json.dumps(dict(version=api('version'),tag=tag,show=api('show',dict(model=MODEL))),indent=2)+'\n')
    rows=[];development=set(selection['review_ids'])
    for r in requests:
        subset='development' if r['review_id'] in development else 'follow_through';dest=a.output/'results'/r['review_id'];dest.mkdir(parents=True,exist_ok=False);tt=tokens(r['review_text']);table=[dict(id=t['id'],text=t['text']) for t in tt]
        row=dict(review_id=r['review_id'],subset=subset,partition_status='failure',subject_status='skipped',source_preserved=True);part=None;result=None
        try:
            body,valid=call('partition',dict(review_text=r['review_text'],source_anchor=r['source_anchor'],token_table=table),cfg,a.output,r['review_id'],subset,a.deadline);row['partition_schema_valid']=valid;part=partition(r,body);row['partition_status']='valid';row['statement_count']=len(part['statements']);(dest/'partition.json').write_text(json.dumps(part,indent=2)+'\n')
        except (ValueError,KeyError,TypeError,ValidationError) as exc:row['partition_failure']=str(exc)
        if part:
            row['subject_status']='failure'
            try:
                body,valid=call('subject',dict(review_text=r['review_text'],source_anchor=r['source_anchor'],supplied_referents=[dict(id='r0',relation='source_setting')],token_table=table,statements=part['statements']),cfg,a.output,r['review_id'],subset,a.deadline);row['subject_schema_valid']=valid;result=classify(r,part,body);row['subject_status']=result['status'];row['subject_errors']=result['errors'];(dest/'subjects.json').write_text(json.dumps(result,indent=2)+'\n')
            except (ValueError,KeyError,TypeError,ValidationError) as exc:row['subject_failure']=str(exc)
        candidate=assemble(r,part,result);assert candidate['source_review_text']==r['review_text'];row.update(original_available=candidate['original_available'],linked_available=candidate['linked_available'],setting_candidates=len(candidate['setting_statement_candidates']),context_statements=len(candidate['context_statements']),held_statements=len(candidate['held_statements']));(dest/'candidate_inputs.json').write_text(json.dumps(candidate,indent=2)+'\n');rows.append(row);(a.output/'outcomes.json').write_text(json.dumps(rows,indent=2)+'\n')
    api('generate',dict(model=MODEL,keep_alive=0));calls=len((a.output/'raw.jsonl').read_text().splitlines());assert calls<=64
    (a.output/'COMPLETE.json').write_text(json.dumps(dict(completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),reviews=len(rows),calls=calls,development_reviews=len(development),follow_through_reviews=len(rows)-len(development)))+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run']);p.add_argument('--requests',type=Path,required=True);p.add_argument('--selection',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float);a=p.parse_args();requests=[json.loads(l) for l in a.requests.read_text().splitlines()];selection=json.loads(a.selection.read_text());assert len(requests)==32 and len({r['review_id'] for r in requests})==32
    if a.action=='freeze':freeze(requests,selection,a.output);print('Frozen32 already-approved reviews,64 calls maximum')
    else:run(a,requests,selection)
