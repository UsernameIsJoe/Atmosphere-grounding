#!/usr/bin/env python3
"""Frozen commercial / sharper-codebook / thinking development comparison."""
import argparse,copy,datetime,hashlib,json,os,subprocess,time
from pathlib import Path
from jsonschema import Draft202012Validator
from commercial_review_refinement import SCHEMA,PROMPT,classify
from atomic_statement_observations import assemble
from statement_first_review import tokens
from run_statement_first_review import api,MODEL,DIGEST

RULES='''
DECISION ORDER AND TIE BREAKERS:
For each supported proposition: identify its subject, choose a claim kind, then
resolve its target from source evidence. These are separate fields, not mutually
exclusive whole-review labels. Split distinct propositions before choosing.

Each entry below gives definition; include; exclude; tie-breaker.
environmental_description: physical or contextual feature/condition; include
play structures, buildings, actual vendor/people presence; exclude value/product
quality and staff praise; choose sensory_experience for explicit perception.
activity_use: doing/using/attending or stated possible/recommended use; include
event attendance and opening/access times; exclude event enjoyment alone; choose
activity_use for participation without an evaluative proposition.
sensory_experience: reported perception; include noise, smell, heat; exclude an
unstated inferred feeling; preserve a separately explicit feeling as another role.
atmosphere_appraisal: evaluation of a setting as a place; include peaceful or
crowded atmosphere when supported; exclude appraisal of staff/products/events;
the evaluated subject, not the listing identity, breaks ties.
personal_feeling: explicitly expressed experience/feeling toward a supported
target; include stated love or relaxation; exclude slogans and inferred emotion;
if the target is unsupported preserve uncertainty rather than assigning r0.
service_appraisal: evaluation of staff/service performance; include friendliness;
exclude physical presence or participation; occupation wording alone never wins.
event_appraisal: evaluation/enjoyment of an event; include explicit event praise;
exclude merely attending; separate participation and appraisal if both exist.
commercial_information: transaction/value/product information; include prices,
deals, product quality; exclude physical layout, presence and opening hours;
commercial subject alone is insufficient, classify what is asserted.
general_statement: supported content outside these setting/use/experience roles;
include generic slogans; exclude meaningful setting content just because no
descriptor exists; unresolved is for ambiguity, not irrelevant content.
unresolved: evidence insufficient to choose; include ambiguous kinds; exclude
clearly supported alternatives; unresolved targets may coexist with known kinds.

Preserve negation and uncertainty. 'Able to relax' is capability/suitability,
not a measurement of people relaxing. No descriptor membership is required.
If a clause can apply to multiple named targets but the source does not resolve
which, do not manufacture one claim per target. Keep target unresolved.
Use schema fields as the decision record; no free-form reasoning is requested.
'''

def dump(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')

def freeze(a):
    rows=list(map(json.loads,a.requests.read_text().splitlines()));assert len(rows)==32
    example_prefixes=['43aff','08068','c7c8'];examples=[];excluded=[]
    recipes=[
      [('Plenty of activities','activity_use','activity_use','Use remains useful beside staff praise.'),('a great staff','staff_service','service_appraisal','Praise evaluates staff, not place atmosphere.')],
      [('open 24 hours','activity_use','activity_use','Opening time is operational use, not a value judgment.'),('the prices are good and specials are great','setting','commercial_information','Value information is context, not physical description; business target must not be guessed.')],
      [('During the night the playgrounds are usually empty','setting','environmental_description','Keep the nighttime condition; do not make an unconditional count.'),('Clark park a few blocks down does have 2 play areas','setting','environmental_description','The explicitly named other place is not automatically the source setting.')]]
    for prefix,items in zip(example_prefixes,recipes):
        r=next(r for r in rows if r['review_id'].startswith(prefix));excluded.append(r['review_id']);snippets=[]
        for quote,about,kind,note in items:
            assert quote in r['review_text'];snippets.append(dict(quote=quote,about=about,claim_kind=kind,boundary_note=note))
        examples.append(dict(review_id=r['review_id'],review_text=r['review_text'],examples=snippets))
    evaluation=[r['review_id'] for r in rows if r['review_id'] not in excluded]
    thinking_prefixes=['273c','15e8','0e830','11f0','00b5','14f7','14ea','13124']
    thinking=[next(r['review_id'] for r in rows if r['review_id'].startswith(p)) for p in thinking_prefixes];assert set(thinking)<=set(evaluation)
    sharp=PROMPT+RULES+'\nAUTHENTIC DEVELOPMENT EXAMPLES (illustrative decisions, not independent gold):\n'+json.dumps(examples,ensure_ascii=False)
    configs=[dict(name='commercial',ids=[r['review_id'] for r in rows],prompt=PROMPT,think=False),dict(name='sharp_examples_off',ids=evaluation,prompt=sharp,think=False),dict(name='sharp_examples_on',ids=thinking,prompt=sharp,think=True)]
    cfg=dict(model=MODEL,digest=DIGEST,schema=SCHEMA,options=dict(temperature=0,seed=42,num_ctx=16384),arms=configs,excluded_example_ids=excluded,thinking_subset_ids=thinking,max_calls=69,max_gpu_usd=2,max_seconds=7200,partition_calls=0,no_inference_retry=True,development_only=True,no_automatic_promotion=True,
        limitations='All32 exposed previously. Sharp definitions and examples are one combined intervention, so their separate effects are not identified. Thinking comparison is paired on8 prespecified reviews. No human gold, accuracy claim or fine-tuning.',
        evaluation='Compare schema/local contracts, exact source preservation, known regression observations, commercial source typing, shared-evidence and target behavior, truncation, errors and runtime. No prompt edits after inference starts.')
    cfg['request_hashes']={r['review_id']:hashlib.sha256(r['review_text'].encode()).hexdigest() for r in rows}
    cfg['partition_hashes']={r['review_id']:hashlib.sha256((a.partitions/'results'/r['review_id']/'partition.json').read_bytes()).hexdigest() for r in rows}
    a.output.mkdir(parents=True,exist_ok=True);p=a.output/'protocol.json'
    if p.exists():assert json.loads(p.read_text())==cfg,'Frozen protocol changed'
    else:dump(p,cfg)
    return cfg,rows

def run(a):
    cfg,rows=freeze(a);assert not(a.output/'STARTED.json').exists(),'Refusing repeated inference'
    dump(a.output/'STARTED.json',dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),deadline=a.deadline))
    subprocess.run(['ollama','pull',MODEL],check=True,timeout=900)
    tag=next(t for t in api('tags')['models'] if t['name']==MODEL);assert tag['digest']==DIGEST
    dump(a.output/'runtime.json',dict(version=api('version'),tag=tag,show=api('show',dict(model=MODEL))))
    lookup={r['review_id']:r for r in rows};total=0
    for arm in cfg['arms']:
        out=a.output/arm['name'];out.mkdir();outcomes=[]
        for rid in arm['ids']:
            timeout=240 if arm['think'] else 180
            if time.time()+timeout+120>a.deadline:raise RuntimeError('Deadline reserve reached; do not retry')
            r=lookup[rid];part=json.loads((a.partitions/'results'/rid/'partition.json').read_text());dest=out/'results'/rid;dest.mkdir(parents=True)
            user=dict(review_text=r['review_text'],source_anchor=r['source_anchor'],supplied_referents=[dict(id='r0',relation='source_setting')],token_table=[dict(id=t['id'],text=t['text']) for t in tokens(r['review_text'])],statements=part['statements'])
            payload=dict(model=MODEL,messages=[dict(role='system',content=arm['prompt']+'\nOUTPUT SCHEMA:\n'+json.dumps(SCHEMA,separators=(',',':'))),dict(role='user',content=json.dumps(user,ensure_ascii=False))],format=SCHEMA,stream=False,think=arm['think'],keep_alive='10m',options=dict(cfg['options'],num_predict=8192 if arm['think'] else 4096))
            rec=dict(review_id=rid,arm=arm['name'],payload=payload,started_at=datetime.datetime.now(datetime.timezone.utc).isoformat());start=time.monotonic();result=None;outcome=dict(review_id=rid,subject_status='failure',source_preserved=True)
            try:
                response=api('chat',payload,timeout=timeout);rec['ollama_response']=response
                if response.get('done') is not True or response.get('done_reason')=='length':raise ValueError('unfinished_or_truncated')
                body=json.loads(response['message']['content']);outcome['schema_valid']=Draft202012Validator(SCHEMA).is_valid(body)
                raw,result,audit=classify(r,part,body);dump(dest/'subjects_raw.json',raw);dump(dest/'subjects.json',result);dump(dest/'normalization_audit.json',audit);outcome.update(subject_status=result['status'],errors=result['errors'])
            except Exception as exc:
                rec['error']=repr(exc);outcome['failure']=repr(exc)
            rec['seconds']=time.monotonic()-start
            with (out/'raw.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n');f.flush();os.fsync(f.fileno())
            total+=1;assert total<=cfg['max_calls'];candidate=assemble(r,part,result);assert candidate['source_review_text']==r['review_text'];dump(dest/'candidate_inputs.json',candidate)
            outcome.update(seconds=rec['seconds'],setting_candidates=len(candidate['setting_statement_candidates']),context_statements=len(candidate['context_statements']),held_statements=len(candidate['held_statements']));outcomes.append(outcome);dump(out/'outcomes.json',outcomes)
            print(arm['name'],rid[:12],round(rec['seconds'],2),outcome['subject_status'],flush=True)
            if 'error' in rec and ('timed out' in rec['error'].lower() or 'urlerror' in rec['error'].lower()):raise RuntimeError('Transport failed; stop to avoid overlapping calls')
        dump(out/'COMPLETE.json',dict(reviews=len(outcomes),calls=len(outcomes)))
    api('generate',dict(model=MODEL,keep_alive=0));dump(a.output/'COMPLETE.json',dict(calls=total,completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run']);p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float);a=p.parse_args()
    if a.action=='freeze':freeze(a);print('Frozen:32 commercial +29 sharper/examples off +8 paired thinking on;69 maximum calls')
    else:run(a)
