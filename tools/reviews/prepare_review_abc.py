#!/usr/bin/env python3
"""CPU-only freeze of label-free model requests and exact source-unit manifest."""
import argparse,hashlib,json
from pathlib import Path
from review_abc import VERSION,SCHEMA,audit_fingerprint,units_from_audit,model_input
from run_statement_first_review import MODEL,DIGEST

def prepare(reference,prompt_path,output):
    audit=json.loads(reference.read_text());assert audit['processing_codebook_version']==VERSION
    prompt=prompt_path.read_text();requests=[];manifest={}
    for r in audit['records']:
        units=units_from_audit(r);rid=r['review_id'];requests.append(dict(review_id=rid,review_sha256=r['review_sha256'],input=model_input(r,units)));manifest[rid]=units
    cfg=dict(codebook_version=VERSION,reference_fingerprint=audit_fingerprint(audit),prompt=prompt,schema=SCHEMA,model=MODEL,digest=DIGEST,think=False,options=dict(temperature=0,seed=42,num_ctx=16384,num_predict=4096),max_calls=len(requests),max_gpu_usd=2,max_seconds=7200,partition_calls=0,no_retry=True,unitization='Fixed human observation units; discovery not assessed',scope='Owner-labeled, development-exposed32 reviews; no independent accuracy',source_specific_examples_in_prompt=False,human_labels_and_notes_in_model_requests=False,request_sha256=hashlib.sha256(''.join(json.dumps(r,sort_keys=True)+'\n' for r in requests).encode()).hexdigest(),prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest())
    manifest_text=json.dumps(manifest,indent=2)+'\n';cfg['unit_manifest_sha256']=hashlib.sha256(manifest_text.encode()).hexdigest()
    output.mkdir(parents=True,exist_ok=False)
    (output/'requests.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in requests));(output/'unit_manifest.json').write_text(manifest_text);(output/'protocol.json').write_text(json.dumps(cfg,indent=2)+'\n');return cfg

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reference',type=Path,required=True);p.add_argument('--prompt',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();cfg=prepare(a.reference,a.prompt,a.output);print(json.dumps({k:v for k,v in cfg.items() if k not in ['prompt','schema']},indent=2))
