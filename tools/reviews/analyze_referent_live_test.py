#!/usr/bin/env python3
"""Replay live outputs and report declared development controls separately."""
import argparse,json,hashlib
from pathlib import Path
from referent_consistency import classify,assemble
from analyze_prompt_refinement import checks

def load(p):return json.loads(p.read_text())

AUDIT=[('273c','Attended a Community meeting here','retain_setting_candidate'),('273c','The staff is friendly','context_only'),('15e8','It has a play structure','retain_setting_candidate'),('0e830','on the weekends all the vendors are there','retain_setting_candidate'),('11f0','Nice event','context_only'),('00b5','1 love 1 human race 1 life','context_only'),('14f7','the adults are able to relax','retain_setting_candidate'),('11f0','enjoy everyone that came out.','hold_unresolved'),('13124','TodayCenter Stage','hold_unresolved'),('13124','West PhillyA','hold_unresolved')]

def routing_audit(candidates):
    labels=['retain_setting_candidate','context_only','hold_unresolved'];columns=labels+['mixed','unmapped'];matrix=[[0]*len(columns) for _ in labels];units=[]
    for prefix,quote,reference in AUDIT:
        rid=next(r for r in candidates if r.startswith(prefix));c=candidates[rid];start=c['source_review_text'].index(quote);end=start+len(quote);obs=c['setting_statement_candidates']+c['context_statements']+c['held_statements'];routes={o['route'] for o in obs if o['source_evidence']['start']<=start<end<=o['source_evidence']['end']};pred=next(iter(routes)) if len(routes)==1 else 'mixed' if routes else 'unmapped';matrix[labels.index(reference)][columns.index(pred)]+=1;units.append(dict(review_id=rid,reference=reference,prediction=pred))
    return dict(rows=labels,columns=columns,matrix=matrix,units=units,scope='Ten previously selected assistant codebook routing observations; post-hoc diagnostic, not independent gold. Prediction uses all observations covering the unchanged source span; mixed/unmapped are explicit.')
def analyze(a):
    requests={r['review_id']:r for r in map(json.loads,a.requests.read_text().splitlines())};raw=list(map(json.loads,(a.run/'raw.jsonl').read_text().splitlines()));outcomes=load(a.run/'outcomes.json');cfg=load(a.run/'protocol.json');candidates={};mismatches=0;details=[]
    for rec in raw:
        rid=rec['review_id'];r=requests[rid];partpath=a.partitions/'results'/rid/'partition.json';part=load(partpath);assert hashlib.sha256(partpath.read_bytes()).hexdigest()==cfg['partition_hashes'][rid];assert hashlib.sha256(r['review_text'].encode()).hexdigest()==cfg['request_hashes'][rid];dest=a.run/'results'/rid
        if 'error' not in rec:
            v,audit=classify(r,part,json.loads(rec['ollama_response']['message']['content']));mismatches+=v!=load(dest/'subjects.json');mismatches+=audit!=load(dest/'audit.json');mismatches+=assemble(r,part,v)!=load(dest/'candidate_inputs.json')
        c=load(dest/'candidate_inputs.json');assert c['source_review_text']==r['review_text'];assert c['descriptor_mapping_state']=='not_run' and not c['mapping_missing_is_zero'] and not c['training_admitted'];candidates[rid]=c
        details.append(dict(review_id=rid,setting=len(c['setting_statement_candidates']),context=len(c['context_statements']),held=len(c['held_statements']),source_preserved=True,in_prompt_example_control=rid.startswith('c7c8')))
    known=checks(candidates);ambiguous=next(c for rid,c in candidates.items() if rid.startswith('13124'))
    known['ambiguous_review_no_setting_admission']=not ambiguous['setting_statement_candidates']
    audit=routing_audit(candidates)
    result=dict(completed=(a.run/'COMPLETE.json').exists(),calls=len(raw),schema_valid=sum(r['schema_valid'] for r in outcomes),full_contracts=sum(r['subject_status']=='valid' for r in outcomes),partial_contracts=sum(r['subject_status']=='partial' for r in outcomes),failed=sum(r['subject_status']=='failure' for r in outcomes),source_preserved=len(candidates),transport_or_processing_errors=sum('error' in r for r in raw),truncations=sum(r.get('ollama_response',{}).get('done_reason')=='length' for r in raw),replay_mismatches=mismatches,known_development_checks=known,details=details,
        semantic_accuracy='Not established; eight development-exposed reviews, including one in-prompt comparison control. Full contracts do not validate meaning or referent identity.')
    a.output.mkdir(parents=True,exist_ok=True);(a.output/'routing_audit.json').write_text(json.dumps(audit,indent=2)+'\n');(a.output/'metrics.json').write_text(json.dumps(result,indent=2)+'\n');assert mismatches==0;return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(analyze(a),indent=2))
