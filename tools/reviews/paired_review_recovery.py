#!/usr/bin/env python3
"""Bounded paired v0.2.1 diagnostic. Original v0.2 artifacts remain unchanged.

Source anchor r0 is host-owned; models may introduce source-quoted alternatives.
This removes metadata-name quote generation, not the need to assess attribution.
"""
import argparse, copy, datetime, hashlib, json, os, subprocess, time, urllib.request
from pathlib import Path
from jsonschema import Draft202012Validator, ValidationError
from linked_review_v0_2 import ROOT, ContractError, scope_from_selections, validate_linked, wrap, assemble

REVISION = 'linked-reviews-0.2.1-schema-text-diagnostic'
ANCHOR = dict(id='r0', relation_to_anchor='source_setting', name_evidence=None, setting_kind='unspecified')
EXPECTED = {'qwen3:8b':'500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41',
            'qwen3.8:27b':'aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813'}
ADDENDUM = '''
INTERFACE REVISION 0.2.1: the host supplies source referent r0. Do NOT generate
r0 or a source-listing name quote in referents. Claims may choose r0 only when
their wording/context actually supports the source setting. Other targets use
r1,r2,... with exact source name evidence when explicitly named, or unresolved
attribution. An empty referents list is correct when all claims concern r0.
Do not assign an event, employee, animal or unclear feeling to r0 merely because
it appears on the listing. Use unresolved referents or no_supported_claim.
Experiencer evidence is null except for explicit personal_feeling claims.
Animals and discarded objects are not people. An unmapped subject must have
descriptor_mentions:[] rather than being forced into one of the seven groups.
Dirty condition alone is not grammatical negation. Qualifiers require the
stated time/weather/negation/etc and attach only to the modified proposition.
Separate enjoyment of an event from appraisal of its physical setting.
'''

def schemas():
    scope=json.loads((ROOT/'configs/reviews/review_v0_2_scope_selector.schema.json').read_text())
    linked=json.loads((ROOT/'configs/reviews/review_v0_2_linked.schema.json').read_text())
    ref=linked['properties']['passage_results']['items']['properties']['referents']['items']['properties']
    ref['id']['pattern']='^r[1-9][0-9]*$'
    ref['relation_to_anchor']['enum']=['other_named_setting','other_implicit_setting','unresolved']
    return {'scope':scope,'linked':linked}

def freeze(requests, output):
    output.mkdir(parents=True,exist_ok=True)
    ss=schemas(); prompts={
        'scope':(ROOT/'prompts/reviews/review_v0_2_scope_selector.txt').read_text(),
        'linked':(ROOT/'prompts/reviews/review_v0_2_linked.txt').read_text().replace('Use local r0... and c0... IDs within each result.', 'Use local c0... claim IDs. Referent IDs follow the interface revision below.')+ADDENDUM}
    for stage in prompts:
        prompts[stage]+='\nOUTPUT SCHEMA (field meanings and required JSON structure):\n'+json.dumps(ss[stage],separators=(',',':'))
    artifact=dict(revision=REVISION,schemas=ss,prompts=prompts,anchor=ANCHOR,
                  options=dict(temperature=0,seed=42,num_ctx=16384),think=False,
                  models=EXPECTED,review_ids=[r['review_id'] for r in requests],
                  review_hashes=[r['review_sha256'] for r in requests],
                  sampling='All 16 previous diagnostic reviews; zero independent untouched cases',
                  max_calls=64,no_inference_retry=True,max_seconds_per_call=180,
                  scope_candidates='One immutable whole-review p0; observed maximum 290 characters',
                  estimand='Paired corrected-pipeline engineering behavior, not independent semantic accuracy')
    p=output/'frozen_protocol.json'
    if p.exists():
        if json.loads(p.read_text())!=artifact:raise ValueError('Frozen protocol differs')
    else:p.write_text(json.dumps(artifact,indent=2)+'\n')
    return artifact

def adapted_linked(request, scope, body):
    Draft202012Validator(schemas()['linked']).validate(body)
    value=copy.deepcopy(body)
    for result in value['passage_results']:
        result['referents'].insert(0,copy.deepcopy(ANCHOR))
    return validate_linked(request,scope,wrap(request,value))

def api(path, body=None, timeout=180):
    req=urllib.request.Request('http://127.0.0.1:11434/api/'+path,
        data=None if body is None else json.dumps(body).encode(),
        headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as r:return json.load(r)

def call(model, stage, user, protocol, output, rid, deadline):
    if time.time()+190>deadline:raise RuntimeError('Deadline reserve reached')
    payload=dict(model=model,messages=[dict(role='system',content=protocol['prompts'][stage]),
        dict(role='user',content=json.dumps(user,ensure_ascii=False))],
        format=protocol['schemas'][stage],stream=False,think=False,keep_alive='5m',
        options=dict(protocol['options'],num_predict=1536 if stage=='scope' else 4096))
    row=dict(review_id=rid,model=model,stage=stage,payload=payload,started_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
    t=time.monotonic()
    try:row['ollama_response']=api('chat',payload)
    except Exception as e:row['transport_error']=repr(e)
    row['seconds']=time.monotonic()-t
    with (output/'raw.jsonl').open('a') as f:f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
    print(model,stage,rid[:12],round(row['seconds'],2),'returned' if 'ollama_response' in row else 'ERROR',flush=True)
    if 'transport_error' in row:raise RuntimeError(row['transport_error'])
    raw=row['ollama_response']
    if not raw.get('done') or raw.get('done_reason')=='length':raise ValueError('unfinished_or_truncated')
    body=json.loads(raw['message']['content'])
    Draft202012Validator(protocol['schemas'][stage]).validate(body)
    return body

def run(requests, output, deadline):
    protocol=freeze(requests,output)
    if (output/'raw.jsonl').exists():raise ValueError('Refusing duplicate run')
    runtime={'version':api('version'),'models':{},'ollama_binary_sha256':hashlib.sha256(Path('/usr/bin/ollama').read_bytes()).hexdigest()}
    outcomes=[]
    for model,expected in EXPECTED.items():
        if time.time()+600>deadline:raise RuntimeError('Insufficient model-loading reserve')
        subprocess.run(['ollama','pull',model],check=True,timeout=min(900,max(1,int(deadline-time.time()-300))))
        tags=api('tags')['models'];tag=next(x for x in tags if x['name']==model)
        show=api('show',dict(model=model));runtime['models'][model]={'tag':tag,'show':show}
        (output/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        if tag['digest']!=expected:raise RuntimeError('Model digest changed: '+model)
        if model.endswith('27b'):
            size=tag.get('details',{}).get('parameter_size','')
            if not any(s in size for s in ['27','28']):raise RuntimeError('Unexpected larger-model size '+size)
        modeldir=output/model.replace(':','_');modeldir.mkdir()
        for r in requests:
            dest=modeldir/r['review_id'];dest.mkdir()
            user=dict(review_text=r['review_text'],source_anchor=r['source_anchor'],
                      passage_candidates=[dict(passage_id='p0',text=r['review_text'])])
            result=dict(model=model,review_id=r['review_id'],scope_status='failure',linked_status='skipped',original_available=False,linked_available=False)
            scope=None;linked=None
            try:
                body=call(model,'scope',user,protocol,output,r['review_id'],deadline)
                candidates=[dict(id='p0',evidence=dict(start=0,end=len(r['review_text']),quote=r['review_text']))]
                scope=scope_from_selections(r,candidates,body)
                result['scope_status']=scope['status'];result['scope_errors']=scope['errors']
                (dest/'scope.json').write_text(json.dumps(scope,indent=2)+'\n')
            except (ValueError,KeyError,TypeError,ValidationError,ContractError) as e:result['scope_failure']=str(e)
            if scope and any(p['decision']=='retain' for p in scope['passages']):
                user=dict(review_text=r['review_text'],source_anchor=r['source_anchor'],
                          supplied_referents=[ANCHOR],retained_passages=[dict(passage_id=p['id'],text=p['evidence']['quote']) for p in scope['passages'] if p['decision']=='retain'])
                result['linked_status']='failure'
                try:
                    body=call(model,'linked',user,protocol,output,r['review_id'],deadline)
                    linked=adapted_linked(r,scope,body)
                    result['linked_status']=linked['status'];result['linked_errors']=linked['errors']
                    (dest/'linked.json').write_text(json.dumps(linked,indent=2)+'\n')
                except (ValueError,KeyError,TypeError,ValidationError,ContractError) as e:result['linked_failure']=str(e)
                candidate=assemble(r,scope,linked,result.get('linked_failure'))
                result.update(original_available=candidate['original_available'],linked_available=candidate['linked_available'])
                (dest/'candidate_inputs.json').write_text(json.dumps(candidate,indent=2)+'\n')
            outcomes.append(result)
            (output/'outcomes.json').write_text(json.dumps(outcomes,indent=2)+'\n')
        api('generate',dict(model=model,keep_alive=0))
    (output/'COMPLETE.json').write_text(json.dumps(dict(completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),reviews_per_model=len(requests),models=list(EXPECTED)))+'\n')

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run']);p.add_argument('--requests',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float);a=p.parse_args()
    requests=[json.loads(l) for l in a.requests.read_text().splitlines() if l.strip()]
    if len(requests)!=16 or len({r['review_id'] for r in requests})!=16:raise ValueError('Expected frozen 16 unique reviews')
    if a.action=='freeze':freeze(requests,a.output);print('Frozen 16-case paired protocol')
    else:run(requests,a.output,a.deadline)
if __name__=='__main__':main()
