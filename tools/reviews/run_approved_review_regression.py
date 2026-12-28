#!/usr/bin/env python3
"""Live revised regression on8 texts within the explicitly approved original16.

Additional-review egress was rejected; this narrower task contains no new texts.
It cannot establish generalization. Baseline output is cached from the prior run.
"""
import argparse,datetime,hashlib,json,subprocess
from pathlib import Path
from paired_review_recovery import api,EXPECTED
from targeted_review_repair import revised_protocol,REVISION
from run_targeted_review_repair import process
from linked_review_v0_2 import load_requests

MODEL='qwen3.8:27b'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--requests',type=Path,required=True);p.add_argument('--baseline-protocol',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float,required=True);a=p.parse_args()
    reg=load_requests(a.requests);base=json.loads(a.baseline_protocol.read_text());assert len(reg)==8 and {r['review_id'] for r in reg}<=set(base['review_ids'])
    protocol=revised_protocol(base);a.output.mkdir(parents=True,exist_ok=True)
    frozen=a.output/'revised_protocol.json'
    if frozen.exists():assert json.loads(frozen.read_text())==protocol
    else:frozen.write_text(json.dumps(protocol,indent=2)+'\n')
    assert not list(a.output.rglob('raw.jsonl')),'Refusing duplicate inference'
    plan=dict(revision=REVISION,scope='8 previously approved regression reviews only; zero additional texts',max_calls=16,model=MODEL,expected_digest=EXPECTED[MODEL],prior_approved_ids=base['review_ids'],regression_ids=[r['review_id'] for r in reg],protocol_sha256=hashlib.sha256(frozen.read_bytes()).hexdigest(),no_retry=True,semantic_reference='Known assistant-inspected development cases, not independent semantic gold',additional_review_test='Blocked by approval review; not executed')
    (a.output/'run_plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    subprocess.run(['ollama','pull',MODEL],check=True,timeout=900)
    tag=next(t for t in api('tags')['models'] if t['name']==MODEL);assert tag['digest']==EXPECTED[MODEL]
    (a.output/'runtime.json').write_text(json.dumps(dict(version=api('version'),tag=tag,show=api('show',dict(model=MODEL))),indent=2)+'\n')
    rows=[]
    for r in reg:
        rows.append(process(r,'revised','regression',protocol,a.output,a.deadline));(a.output/'outcomes.json').write_text(json.dumps(rows,indent=2)+'\n')
    api('generate',dict(model=MODEL,keep_alive=0));calls=sum(len(p.read_text().splitlines()) for p in a.output.rglob('raw.jsonl'));assert calls<=16
    (a.output/'COMPLETE.json').write_text(json.dumps(dict(completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),calls=calls,regression_reviews=8,additional_reviews=0))+'\n')
