#!/usr/bin/env python3
"""Source/contract summary and named development regressions; no gold accuracy."""
import argparse,collections,json
from pathlib import Path

def analyze(run,requests,out):
    out.mkdir(parents=True,exist_ok=True);rows=json.loads((run/'outcomes.json').read_text());raw=[json.loads(l) for l in (run/'raw.jsonl').read_text().splitlines()];summaries={};details=[];lookup={r['review_id']:r for r in requests}
    for row in rows:
        candidate=json.loads((run/'results'/row['review_id']/'candidate_inputs.json').read_text())
        row.setdefault('partition_status','valid' if row.get('partition_reused') else 'failure')
        row.setdefault('original_available',candidate['original_available'])
    for subset in ['development','follow_through']:
        rr=[r for r in rows if r['subset']==subset];ss=collections.Counter();kk=collections.Counter();ee=collections.Counter();routes=collections.Counter()
        for row in rr:
            dest=run/'results'/row['review_id'];p=dest/'subjects.json'
            if p.exists():
                result=json.loads(p.read_text());ss.update(s['about'] for s in result['statements']);kk.update(s['claim_kind'] for s in result['statements']);routes.update(s['route'] for s in result['statements']);ee.update(e['unit']+':'+e['reason'] for e in result['errors'])
            c=json.loads((dest/'candidate_inputs.json').read_text());assert c['source_review_text']==lookup[row['review_id']]['review_text'];details.append(dict(review_id=row['review_id'],subset=subset,source_preserved=True,setting_statements=len(c['setting_statement_candidates']),context_statements=len(c['context_statements']),held_statements=len(c['held_statements']),descriptor_mapping_state=c['descriptor_mapping_state']))
        summaries[subset]=dict(reviews=len(rr),partition_valid=sum(r['partition_status']=='valid' for r in rr),subject_full_contract=sum(r['subject_status']=='valid' for r in rr),subject_partial=sum(r['subject_status']=='partial' for r in rr),subject_skipped=sum(r['subject_status']=='skipped' for r in rr),setting_available=sum(r['original_available'] for r in rr),setting_candidates=sum(r['setting_candidates'] for r in rr),context_statements=sum(r['context_statements'] for r in rr),held_statements=sum(r['held_statements'] for r in rr),subject_types=dict(ss),claim_kinds=dict(kk),routes=dict(routes),errors=dict(ee))
    def candidate(prefix):
        rid=next(r['review_id'] for r in requests if r['review_id'].startswith(prefix));return json.loads((run/'results'/rid/'candidate_inputs.json').read_text())
    def has_text(records,text):return any(text.lower() in r['source_evidence']['quote'].lower() for r in records)
    staff=candidate('43aff');meeting=candidate('273c');play=candidate('15e8');vendors=candidate('0e830');event=candidate('11f0');slogan=candidate('00b5');comparison=candidate('c7c8');modes=candidate('14f7')
    observed={
      'activities_preserved_next_to_staff':has_text(staff['setting_statement_candidates'],'activities'),
      'staff_separate_context_in_activities_review':has_text(staff['context_statements'],'staff') and not has_text(staff['setting_statement_candidates'],'staff'),
      'meeting_use_preserved':has_text(meeting['setting_statement_candidates'],'Community meeting'),
      'meeting_staff_separate_context':has_text(meeting['context_statements'],'staff') and not has_text(meeting['setting_statement_candidates'],'staff'),
      'play_structure_preserved_without_descriptor_gate':has_text(play['setting_statement_candidates'],'play structure') and play['descriptor_mapping_state']=='not_run',
      'vendors_preserved_without_noun_whitelist':has_text(vendors['setting_statement_candidates'],'vendors') and vendors['descriptor_mapping_state']=='not_run',
      'isolated_event_not_setting_atmosphere':not event['setting_statement_candidates'] and bool(event['context_statements']),
      'general_slogan_not_setting_feeling':not any('human race' in r['source_evidence']['quote'].lower() and r['claim_kind']=='personal_feeling' for r in slogan['setting_statement_candidates']),
      'other_place_referent_preserved':any(s['relation_to_source']=='other_named_setting' for s in comparison['setting_statement_candidates']),
      'night_qualifier_preserved':any('night' in q['span']['quote'].lower() for s in comparison['setting_statement_candidates'] for q in s['qualifiers']),
      'capability_distinguished':any(s['assertion_mode']=='capability_suitability' and ('able' in s['source_evidence']['quote'].lower()) for s in modes['setting_statement_candidates'])}
    result=dict(state='completed' if (run/'COMPLETE.json').exists() else 'partial',reviews=len(rows),calls=len(raw),partition_calls=sum(r['stage']=='partition' for r in raw),subject_calls=sum(r['stage']=='subject' for r in raw),transport_errors=sum('transport_error' in r for r in raw),truncations=sum(r.get('ollama_response',{}).get('done_reason')=='length' for r in raw),summaries=summaries,known_regression_observations=observed,
        semantic_accuracy='Not established: all32 reviews are development-exposed; named checks are codebook-based assistant diagnostics, not independent gold',
        descriptor_accuracy='Not tested; mapping explicitly not run, never inferred zero',details=details)
    (out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n');return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=analyze(a.run,[json.loads(l) for l in a.requests.read_text().splitlines()],a.output);print(json.dumps({k:v for k,v in r.items() if k!='details'},indent=2))
