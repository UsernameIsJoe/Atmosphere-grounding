#!/usr/bin/env python3
"""Explicit post-observation definition arm; reuses frozen source partitions.

Initial v0.3 results remain unchanged. This is a development retest, never an
independent confirmation or a retroactive correction of the first run.
"""
import argparse,copy,datetime,json,time
from pathlib import Path
from statement_first_review import tokens,classify,assemble
from run_statement_first_review import call,api

REVISION='statement-first-0.3.1-kind-definitions'
DEFINITIONS='''
OPERATIONAL CLAIM-KIND DEFINITIONS: classify the proposition, not just its noun.
environmental_description: a stated physical/contextual condition or feature.
activity_use: a reported, historical, possible or recommended activity/use or
participation. A report of attending, visiting or using a setting is activity_use,
including one-time participation; it need not evaluate or describe the venue.
sensory_experience: reported noise, heat, smell, shade or similar perception.
atmosphere_appraisal: an evaluation of the setting AS A PLACE. Staff quality and
event quality are not this kind, even when the source is a place listing.
personal_feeling: a stated feeling of an experiencer with a supported target.
service_appraisal: evaluation of staff, employees, service or transactions.
event_appraisal: evaluation of an event's quality/enjoyment. Merely mentioning or
participating in an event is NOT an appraisal. about=event does NOT imply
claim_kind=event_appraisal. Event participation/use can be activity_use.
general_statement: a statement not supported as setting/use/experience content.
unresolved: insufficient support to choose a kind.

Make about, kind and setting association SEPARATE decisions. A factual event-use
statement with a supported setting association remains useful use information;
do not turn it into event praise or discard it because a neighboring statement
evaluates staff. Here/there and full-review context may support the source setting
when no competing setting exists; record that support as context_supported.
An employee appraisal remains staff_service even when its listing is r0.
Retain negation, uncertainty and capability as stated, not measured zero/presence.
'''

def protocol(original):
    cfg=copy.deepcopy(original);before,after=cfg['prompts']['subject'].split('\nOUTPUT SCHEMA:\n');cfg['prompts']['subject']=before+DEFINITIONS+'\nOUTPUT SCHEMA:\n'+after;cfg['definition_revision']=REVISION;return cfg

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--initial-run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--deadline',type=float,required=True);a=p.parse_args();assert (a.initial_run/'COMPLETE.json').exists(),'Initial frozen run must finish first'
    rows=[json.loads(l) for l in a.requests.read_text().splitlines()];assert len(rows)==32
    old=json.loads((a.initial_run/'protocol.json').read_text());cfg=protocol(old);a.output.mkdir(parents=True,exist_ok=True);assert not(a.output/'raw.jsonl').exists()
    (a.output/'protocol.json').write_text(json.dumps(cfg,indent=2)+'\n');(a.output/'amendment.json').write_text(json.dumps(dict(revision=REVISION,reason='Observed event participation wrongly classified event_appraisal in initial frozen run. Add general operational definitions for all claim kinds; no source-specific quoted examples or noun blacklist.',max_extra_calls=32,total_experiment_max_calls=96,partitions_reused_without_change=True,model_schema_options_unchanged=True,selection='Same32 development-exposed cases; no independent validation claim',further_tuning='No further automatic kind/prompt edits in this diagnostic'),indent=2)+'\n')
    development=set(json.loads((a.initial_run/'run_plan.json').read_text())['development_ids']);results=[]
    for r in rows:
        rid=r['review_id'];partpath=a.initial_run/'results'/rid/'partition.json';dest=a.output/'results'/rid;dest.mkdir(parents=True,exist_ok=False);rec=dict(review_id=rid,subset='development' if rid in development else 'follow_through',subject_status='skipped',partition_reused=partpath.exists());part=json.loads(partpath.read_text()) if partpath.exists() else None;result=None
        if part:
            try:
                body,valid=call('subject',dict(review_text=r['review_text'],source_anchor=r['source_anchor'],supplied_referents=[dict(id='r0',relation='source_setting')],token_table=[dict(id=t['id'],text=t['text']) for t in tokens(r['review_text'])],statements=part['statements']),cfg,a.output,rid,rec['subset'],a.deadline);rec['subject_schema_valid']=valid;result=classify(r,part,body);rec['subject_status']=result['status'];rec['subject_errors']=result['errors'];(dest/'subjects.json').write_text(json.dumps(result,indent=2)+'\n')
            except (ValueError,KeyError,TypeError) as exc:rec['failure']=str(exc);rec['subject_status']='failure'
        candidate=assemble(r,part,result);(dest/'candidate_inputs.json').write_text(json.dumps(candidate,indent=2)+'\n');rec.update(source_preserved=candidate['source_preserved'],setting_candidates=len(candidate['setting_statement_candidates']),context_statements=len(candidate['context_statements']),held_statements=len(candidate['held_statements']));results.append(rec);(a.output/'outcomes.json').write_text(json.dumps(results,indent=2)+'\n')
    api('generate',dict(model=cfg['model'],keep_alive=0));(a.output/'COMPLETE.json').write_text(json.dumps(dict(completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),reviews=len(results),calls=len((a.output/'raw.jsonl').read_text().splitlines()),partition_calls=0))+'\n')
