#!/usr/bin/env python3
"""Run a CPU-prepared frozen ABC packet against local Ollama. No pod rental."""
import argparse,datetime,hashlib,json,os,subprocess,time
from pathlib import Path
from jsonschema import Draft202012Validator
from review_abc import VERSION,compile_labels,assemble
from run_statement_first_review import api

def dump(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def run(packet,output,deadline):
    cfg=json.loads((packet/'protocol.json').read_text());assert cfg['codebook_version']==VERSION
    raw_requests=(packet/'requests.jsonl').read_text();assert hashlib.sha256(raw_requests.encode()).hexdigest()==cfg['request_sha256'];requests=list(map(json.loads,raw_requests.splitlines()));raw_units=(packet/'unit_manifest.json').read_text();assert hashlib.sha256(raw_units.encode()).hexdigest()==cfg['unit_manifest_sha256'];units=json.loads(raw_units);assert len(requests)==cfg['max_calls'];output.mkdir(parents=True,exist_ok=False);dump(output/'protocol.json',cfg)
    subprocess.run(['ollama','pull',cfg['model']],check=True,timeout=900);tag=next(t for t in api('tags')['models'] if t['name']==cfg['model']);assert tag['digest']==cfg['digest'];dump(output/'runtime.json',dict(version=api('version'),tag=tag));predictions=[];outcomes=[]
    for request in requests:
        if time.time()+360>deadline:raise RuntimeError('Deadline reserve reached; retain partial output')
        rid=request['review_id'];r=dict(request['input'],review_sha256=request['review_sha256']);body=None;record=dict(review_id=rid,started_at=datetime.datetime.now(datetime.timezone.utc).isoformat());start=time.monotonic()
        payload=dict(model=cfg['model'],messages=[dict(role='system',content=cfg['prompt']+'\nOUTPUT SCHEMA:\n'+json.dumps(cfg['schema'],separators=(',',':'))),dict(role='user',content=json.dumps(request['input'],ensure_ascii=False))],format=cfg['schema'],stream=False,think=False,keep_alive='10m',options=cfg['options']);record['payload']=payload
        try:
            response=api('chat',payload,timeout=240);record['ollama_response']=response
            if not response.get('done') or response.get('done_reason')=='length':raise ValueError('unfinished_or_truncated')
            body=json.loads(response['message']['content'])
        except Exception as exc:record['error']=repr(exc)
        record['seconds']=time.monotonic()-start
        with (output/'raw.jsonl').open('a') as f:f.write(json.dumps(record)+'\n');f.flush();os.fsync(f.fileno())
        compiled=compile_labels(r,units[rid],body);dest=output/'results'/rid;dest.mkdir(parents=True);dump(dest/'decisions.json',compiled);dump(dest/'candidate_inputs.json',assemble(r,compiled));predictions.append(dict(review_id=rid,output=body));outcomes.append(dict(review_id=rid,status=compiled['status'],schema_valid=Draft202012Validator(cfg['schema']).is_valid(body),seconds=record['seconds']));dump(output/'predictions.json',dict(codebook_version=VERSION,reference_fingerprint=cfg['reference_fingerprint'],predictions=predictions));dump(output/'outcomes.json',outcomes);print(rid[:12],compiled['status'],round(record['seconds'],2),flush=True)
        if 'error' in record and ('timed out' in record['error'].lower() or 'urlerror' in record['error'].lower()):raise RuntimeError('Transport failure; stop without retry')
        if len(outcomes)==8 and any(not x['schema_valid'] for x in outcomes):raise RuntimeError('Smoke schema check failed; stop before continuation')
    api('generate',dict(model=cfg['model'],keep_alive=0));dump(output/'COMPLETE.json',dict(calls=len(outcomes),completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--packet',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float,required=True);a=p.parse_args();run(a.packet,a.output,a.deadline)
