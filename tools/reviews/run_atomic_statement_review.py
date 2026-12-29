#!/usr/bin/env python3
"""Explicit structural development arm: multiple observations per fixed parent."""
import argparse,datetime,json,subprocess
from pathlib import Path
from statement_first_review import tokens
from atomic_statement_observations import VERSION,SCHEMA,PROMPT,classify,assemble
from run_statement_first_review import api,call,MODEL,DIGEST

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--initial-run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--selection',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float,required=True);a=p.parse_args();rows=[json.loads(l) for l in a.requests.read_text().splitlines()];assert len(rows)==32
    a.output.mkdir(parents=True,exist_ok=True);assert not(a.output/'raw.jsonl').exists();development=set(json.loads(a.selection.read_text())['review_ids'])
    cfg=dict(version=VERSION,model=MODEL,digest=DIGEST,schemas={'subject':SCHEMA},prompts={'subject':PROMPT+'\nOUTPUT SCHEMA:\n'+json.dumps(SCHEMA,separators=(',',':'))},options=dict(temperature=0,seed=42,num_ctx=16384),think=False)
    (a.output/'protocol.json').write_text(json.dumps(cfg,indent=2)+'\n');(a.output/'amendment.json').write_text(json.dumps(dict(reason='Observed one-label-per-parent bottleneck for vendor presence plus appraisal and multi-place comparison. Replace decision cardinality with multiple source-backed atomic observations; reuse unchanged source partitions.',development_only=True,new_source_texts=0,max_extra_calls=32,overall_max_calls=128,max_gpu_usd=2,max_seconds=7200,no_further_automatic_edits=True),indent=2)+'\n')
    subprocess.run(['ollama','pull',MODEL],check=True,timeout=900);tag=next(x for x in api('tags')['models'] if x['name']==MODEL);assert tag['digest']==DIGEST
    (a.output/'runtime.json').write_text(json.dumps(dict(version=api('version'),tag=tag,show=api('show',dict(model=MODEL))),indent=2)+'\n');results=[]
    for r in rows:
        rid=r['review_id'];part=json.loads((a.initial_run/'results'/rid/'partition.json').read_text());dest=a.output/'results'/rid;dest.mkdir(parents=True,exist_ok=False);rec=dict(review_id=rid,subset='development' if rid in development else 'follow_through',partition_reused=True,subject_status='failure');result=None
        try:
            raw,valid=call('subject',dict(review_text=r['review_text'],source_anchor=r['source_anchor'],supplied_referents=[dict(id='r0',relation='source_setting')],token_table=[dict(id=t['id'],text=t['text']) for t in tokens(r['review_text'])],statements=part['statements']),cfg,a.output,rid,rec['subset'],a.deadline);rec['subject_schema_valid']=valid;result=classify(r,part,raw);rec['subject_status']=result['status'];rec['subject_errors']=result['errors'];(dest/'subjects.json').write_text(json.dumps(result,indent=2)+'\n')
        except (ValueError,KeyError,TypeError) as exc:rec['failure']=str(exc)
        c=assemble(r,part,result);(dest/'candidate_inputs.json').write_text(json.dumps(c,indent=2)+'\n');rec.update(source_preserved=True,setting_candidates=len(c['setting_statement_candidates']),context_statements=len(c['context_statements']),held_statements=len(c['held_statements']));results.append(rec);(a.output/'outcomes.json').write_text(json.dumps(results,indent=2)+'\n')
    api('generate',dict(model=MODEL,keep_alive=0));(a.output/'COMPLETE.json').write_text(json.dumps(dict(completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),reviews=len(rows),calls=len((a.output/'raw.jsonl').read_text().splitlines()),partition_calls=0))+'\n')
