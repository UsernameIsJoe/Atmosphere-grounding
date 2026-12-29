#!/usr/bin/env python3
"""Replay frozen prompt arms and report engineering/development observations."""
import argparse,collections,hashlib,json,statistics
from pathlib import Path
from commercial_review_refinement import classify
from atomic_statement_observations import assemble

def load(p):return json.loads(p.read_text())
def checks(candidates):
    def get(prefix):return next((v for k,v in candidates.items() if k.startswith(prefix)),None)
    def has(c,route,text):return any(text.lower() in o['source_evidence']['quote'].lower() for o in c[route])
    S='setting_statement_candidates';C='context_statements';result={}
    recipes=[('43aff','activities_preserved',lambda c:has(c,S,'activities')),('43aff','staff_separate_context',lambda c:has(c,C,'staff') and not has(c,S,'staff')),
      ('273c','meeting_preserved',lambda c:has(c,S,'Community meeting')),('273c','meeting_staff_context',lambda c:has(c,C,'staff') and not has(c,S,'staff')),
      ('15e8','play_structure_preserved',lambda c:has(c,S,'play structure')),('0e830','vendors_preserved',lambda c:has(c,S,'vendors')),
      ('11f0','isolated_event_context',lambda c:not c[S] and bool(c[C])),('00b5','slogan_not_setting_feeling',lambda c:not any('human race' in o['source_evidence']['quote'].lower() and o['claim_kind']=='personal_feeling' for o in c[S])),
      ('c7c8','other_place_preserved',lambda c:any(o['relation_to_source']=='other_named_setting' for o in c[S])),('c7c8','night_condition_preserved',lambda c:any('night' in q['span']['quote'].lower() for o in c[S] for q in o['qualifiers'])),
      ('14f7','capability_distinguished',lambda c:any(o['assertion_mode']=='capability_suitability' and 'able' in o['source_evidence']['quote'].lower() for o in c[S]))]
    for prefix,name,fn in recipes:
        c=get(prefix);result[name]=fn(c) if c else None
    c=get('08068')
    if c:
        allobs=c[S]+c[C]+c['held_statements']
        for word in ['prices','specials']:
            selected=[o for o in allobs if word in o['source_evidence']['quote'].lower()]
            result[word+'_commercial_context']=bool(selected) and all(o['claim_kind']=='commercial_information' and o['route']=='context_only' for o in selected)
        result['opening_hours_preserved']=has(c,S,'24 hours')
        # Additional inspection check: preservation does not establish correct kind.
        result['opening_hours_operational_kind']=any('24 hours' in o['source_evidence']['quote'].lower() and o['claim_kind']=='activity_use' for o in c[S])
    return result

def analyze(a):
    cfg=load(a.run/'protocol.json');requests={r['review_id']:r for r in map(json.loads,a.requests.read_text().splitlines())};report=dict(development_only=True,independent_semantic_accuracy_estimated=False,arms={},replay_mismatches=0)
    candidates_by_arm={}
    for arm in cfg['arms']:
        root=a.run/arm['name'];raw=list(map(json.loads,(root/'raw.jsonl').read_text().splitlines())) if (root/'raw.jsonl').exists() else [];outcomes=load(root/'outcomes.json') if (root/'outcomes.json').exists() else [];candidates={};errors=collections.Counter();kinds=collections.Counter();obs=0;shared=0
        for rec in raw:
            rid=rec['review_id'];r=requests[rid];part=load(a.partitions/'results'/rid/'partition.json');dest=root/'results'/rid
            assert hashlib.sha256(r['review_text'].encode()).hexdigest()==cfg['request_hashes'][rid]
            assert hashlib.sha256((a.partitions/'results'/rid/'partition.json').read_bytes()).hexdigest()==cfg['partition_hashes'][rid]
            if 'error' not in rec:
                body=json.loads(rec['ollama_response']['message']['content']);v,n,audit=classify(r,part,body)
                report['replay_mismatches']+=v!=load(dest/'subjects_raw.json');report['replay_mismatches']+=n!=load(dest/'subjects.json');report['replay_mismatches']+=audit!=load(dest/'normalization_audit.json');candidate=assemble(r,part,n);report['replay_mismatches']+=candidate!=load(dest/'candidate_inputs.json')
                errors.update(e['unit']+':'+e['reason'] for e in n['errors']);kinds.update(o['claim_kind'] for o in n['statements']);obs+=len(n['statements']);shared+=sum(len(u['observation_ids'])>1 for u in n['evidence_units'])
            c=load(dest/'candidate_inputs.json');assert c['source_review_text']==r['review_text'];assert c['descriptor_mapping_state']=='not_run' and c['mapping_missing_is_zero'] is False and c['training_admitted'] is False;candidates[rid]=c
        candidates_by_arm[arm['name']]=candidates;timings=[r['seconds'] for r in raw];report['arms'][arm['name']]=dict(planned=len(arm['ids']),calls=len(raw),completed=(root/'COMPLETE.json').exists(),schema_valid=sum(o.get('schema_valid',False) for o in outcomes),full_contracts=sum(o['subject_status']=='valid' for o in outcomes),partial_contracts=sum(o['subject_status']=='partial' for o in outcomes),failed=sum(o['subject_status']=='failure' for o in outcomes),source_preserved=len(candidates),observations=obs,shared_source_units=shared,claim_kinds=dict(kinds),errors=dict(errors),transport_or_processing_errors=sum('error' in r for r in raw),truncations=sum(r.get('ollama_response',{}).get('done_reason')=='length' for r in raw),thinking_responses=sum(bool(r.get('ollama_response',{}).get('message',{}).get('thinking')) for r in raw),seconds_total=sum(timings),seconds_median=statistics.median(timings) if timings else None,known_development_observations=checks(candidates))
    paired=[];paired_timings={};paired_contracts={}
    for arm in ['sharp_examples_off','sharp_examples_on']:
        rows=load(a.run/arm/'outcomes.json') if (a.run/arm/'outcomes.json').exists() else []
        matched=[r for r in rows if r['review_id'] in cfg['thinking_subset_ids']]
        paired_timings[arm]=dict(reviews=len(matched),seconds_total=sum(r['seconds'] for r in matched),seconds_median=statistics.median([r['seconds'] for r in matched]) if matched else None)
        paired_contracts[arm]=dict(full=sum(r['subject_status']=='valid' for r in matched),partial=sum(r['subject_status']=='partial' for r in matched),failed=sum(r['subject_status']=='failure' for r in matched),known_observations=checks({rid:c for rid,c in candidates_by_arm[arm].items() if rid in cfg['thinking_subset_ids']}))
    for rid in cfg['thinking_subset_ids']:
        row=dict(review_id=rid)
        for arm in ['sharp_examples_off','sharp_examples_on']:
            c=candidates_by_arm[arm].get(rid);row[arm]=dict(setting=len(c['setting_statement_candidates']),context=len(c['context_statements']),held=len(c['held_statements'])) if c else None
        paired.append(row)
    report['paired_thinking_counts']=paired
    report['paired_thinking_runtime']=paired_timings;report['paired_thinking_contracts']=paired_contracts
    shared_ids=set(cfg['arms'][1]['ids']);matched={}
    sources=[('commercial',a.run/'commercial'),('sharp_examples_off',a.run/'sharp_examples_off')]
    if a.baseline:sources.insert(0,('previous_atomic',a.baseline))
    for name,root in sources:
        rows=load(root/'outcomes.json') if (root/'outcomes.json').exists() else []
        rr=[r for r in rows if r['review_id'] in shared_ids];cs={r['review_id']:load(root/'results'/r['review_id']/'candidate_inputs.json') for r in rr}
        matched[name]=dict(reviews=len(rr),full_contracts=sum(r['subject_status']=='valid' for r in rr),partial_contracts=sum(r['subject_status']=='partial' for r in rr),known_observations=checks(cs))
    report['matched_29_comparison']=matched
    report['limits']='Known checks are assistant-authored development observations, not gold accuracy. Examples are excluded from sharper-arm evaluation. Definitions/examples effects are combined. Thinking subset fixed before inference. Runtime includes cold load; do not treat whole-arm medians as paired speed estimates.'
    a.output.mkdir(parents=True,exist_ok=True);(a.output/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');assert report['replay_mismatches']==0;return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline',type=Path);a=p.parse_args();print(json.dumps(analyze(a),indent=2))
