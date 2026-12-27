#!/usr/bin/env python3
"""Execute a frozen compact batch against localhost Ollama; no retries or labels.

Batch JSON contains base_request and cases[{review_id,user_content}]. One process
executes at most 16 calls, writing/flush-syncing each raw response before the next.
"""
import argparse,copy,json,time,urllib.request,datetime,os
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--batch',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--host',default='http://127.0.0.1:11434');a=p.parse_args()
    b=json.loads(a.batch.read_text());cases=b['cases']
    if not (0<len(cases)<=16):raise ValueError('Bounded batch requires 1-16 calls')
    if a.output.exists():raise ValueError('Refusing to overwrite an existing raw run')
    for index,case in enumerate(cases):
        payload=copy.deepcopy(b['base_request']);payload['messages'].append({'role':'user','content':case['user_content']})
        start=time.monotonic();record=dict(stage=b['stage'],review_id=case['review_id'],created_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
        try:
            req=urllib.request.Request(a.host.rstrip('/')+'/api/chat',json.dumps(payload).encode(),{'Content-Type':'application/json'})
            with urllib.request.urlopen(req,timeout=180) as r:record['ollama_response']=json.load(r)
        except Exception as exc:record['transport_error']=type(exc).__name__+': '+str(exc)
        record['seconds']=round(time.monotonic()-start,3)
        with a.output.open('a') as handle:handle.write(json.dumps(record)+'\n');handle.flush();os.fsync(handle.fileno())
        print(index+1,len(cases),b['stage'],case['review_id'][:12],record['seconds'],'ERROR' if record.get('transport_error') else 'returned',flush=True)
        if record.get('transport_error'):raise RuntimeError('Stopping bounded batch on transport failure; no automatic retry')
if __name__=='__main__':main()
