#!/usr/bin/env python3
"""Replay baseline/revised outputs with/without local admission checks.

Diagnostic failure detectors cover known development cases only; they are not
an independent semantic score. Preserve raw/guarded yield and original fallback.
"""
import argparse,collections,json
from pathlib import Path
from targeted_review_repair import guard_linked,has,ANIMALS,SETTING,EVENT_APPRAISAL,SLOGAN
from linked_review_v0_2 import assemble

def flags(linked):
    out=[]
    if not linked:return out
    for p in linked['passage_results']:
        for c in p['claims']:
            q=c['evidence']['quote']
            if c['kind']=='atmosphere_appraisal' and has(EVENT_APPRAISAL,q) and not has(SETTING,q):out.append('isolated_event_as_place_atmosphere')
            if c['kind']=='personal_feeling' and has(SLOGAN,q) and not has(SETTING,q):out.append('general_slogan_as_place_feeling')
            for m in c['descriptor_mentions']:
                if m['entity_group']=='people' and has(ANIMALS,q) and not has(r'people|person|child|children|kid|kids|crowd|crowded',q):out.append('animal_to_people')
                if m['entity_group']=='vegetation' and has(r'field',q) and not has(r'grass|grassy|tree|trees|plant|plants|vegetation|lawn',q):out.append('unstated_field_material')
    return out

def analyze(baseline,newrun,requests,output):
    rows=[]
    for r in requests:
        for arm,root in [('baseline',baseline/'qwen3.8_27b'),('revised',newrun/'regression/revised')]:
            dest=root/r['review_id'];scope=json.loads((dest/'scope.json').read_text());lp=dest/'linked.json';linked=json.loads(lp.read_text()) if lp.exists() else None
            for guarded in [False,True]:
                record=linked;audit=[]
                if guarded and linked:record,audit=guard_linked(r,linked)
                candidate=assemble(r,scope,record)
                if guarded:
                    unguarded=assemble(r,scope,linked);assert candidate['original_passages']==unguarded['original_passages']
                name=arm+('_guarded' if guarded else '_raw')
                row=dict(review_id=r['review_id'],variant=name,scope_status=scope['status'],scope_decisions=[p['decision'] for p in scope['passages']],linked_status=linked['status'] if linked else 'skipped',original_available=candidate['original_available'],linked_available=candidate['linked_available'],claims=sum(len(p['claims']) for p in record['passage_results']) if record else 0,descriptor_candidates=len(candidate['descriptor_candidates']),known_failure_flags=flags(record),quarantine=[{k:v for k,v in x.items() if k!='record'} for x in audit])
                rows.append(row)
                if guarded and linked:
                    out=output/name/r['review_id'];out.mkdir(parents=True,exist_ok=True)
                    (out/'guarded_linked.json').write_text(json.dumps(record,indent=2)+'\n');(out/'candidate_inputs.json').write_text(json.dumps(candidate,indent=2)+'\n');(out/'quarantine.json').write_text(json.dumps(audit,indent=2)+'\n')
    summaries={}
    for variant in dict.fromkeys(r['variant'] for r in rows):
        rr=[r for r in rows if r['variant']==variant]
        summaries[variant]=dict(reviews=len(rr),original_available=sum(r['original_available'] for r in rr),linked_available=sum(r['linked_available'] for r in rr),raw_full_linked_contracts=sum(r['linked_status']=='valid' for r in rr),claims=sum(r['claims'] for r in rr),descriptor_candidates=sum(r['descriptor_candidates'] for r in rr),known_failure_flags=dict(collections.Counter(f for r in rr for f in r['known_failure_flags'])),quarantine_reasons=dict(collections.Counter(q['reason'] for r in rr for q in r['quarantine'])))
    result=dict(scope='Known regression cases only; additional16 test blocked and not run',semantic_accuracy='Not established; known detectors and assistant review are not independent labels',summaries=summaries,reviews=rows)
    output.mkdir(parents=True,exist_ok=True);(output/'ablation.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=analyze(a.baseline,a.run,[json.loads(l) for l in a.requests.read_text().splitlines()],a.output);print(json.dumps(r['summaries'],indent=2))
