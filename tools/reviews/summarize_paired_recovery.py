#!/usr/bin/env python3
"""Summarize actual paired diagnostic artifacts without inventing semantic labels."""
import argparse,collections,hashlib,json,statistics
from pathlib import Path

def summarize(run):
    rows=json.loads((run/'outcomes.json').read_text())
    raw=[json.loads(l) for l in (run/'raw.jsonl').read_text().splitlines() if l.strip()]
    result={'completed':(run/'COMPLETE.json').exists(),'semantic_accuracy':'not_established_no_independent_gold',
            'models':{},'actual_calls':len(raw),'inference_retries':0,'untouched_reviews':0}
    for model in dict.fromkeys(x['model'] for x in rows):
        rr=[x for x in rows if x['model']==model];calls=[x for x in raw if x['model']==model]
        stages={stage:[x for x in calls if x['stage']==stage] for stage in ['scope','linked']}
        errors=collections.Counter(e['error'] for x in rr for e in x.get('linked_errors',[]))
        result['models'][model]={'reviews_processed':len(rr),
            'scope':dict(calls=len(stages['scope']),valid=sum(x['scope_status']=='valid' for x in rr)),
            'linked':dict(calls=len(stages['linked']),valid=sum(x['linked_status']=='valid' for x in rr),
                          partial=sum(x['linked_status']=='partial' for x in rr),skipped=sum(x['linked_status']=='skipped' for x in rr)),
            'original_available':sum(x['original_available'] for x in rr),
            'linked_available':sum(x['linked_available'] for x in rr),
            'linked_errors':dict(errors),
            'transport_errors':sum('transport_error' in x for x in calls),
            'truncated':sum(x.get('ollama_response',{}).get('done_reason')=='length' for x in calls),
            'call_seconds_total':round(sum(x['seconds'] for x in calls),3),
            'median_scope_seconds':round(statistics.median(x['seconds'] for x in stages['scope']),3) if stages['scope'] else None,
            'median_linked_seconds':round(statistics.median(x['seconds'] for x in stages['linked']),3) if stages['linked'] else None,
            'generated_tokens':sum(x.get('ollama_response',{}).get('eval_count',0) for x in calls)}
    models=list(result['models'])
    if len(models)==2:
        aa={x['review_id']:x for x in rows if x['model']==models[0]};bb={x['review_id']:x for x in rows if x['model']==models[1]}
        both=set(aa)&set(bb)
        retained=[i for i in both if aa[i]['original_available'] and bb[i]['original_available']]
        result['paired']={'same_reviews_processed':len(both),'both_retain_original':len(retained),
            'scope_status_agreement':sum(aa[i]['scope_status']==bb[i]['scope_status'] for i in both),
            'both_retained_linked_valid':{m:sum((aa if j==0 else bb)[i]['linked_status']=='valid' for i in retained) for j,m in enumerate(models)},
            'original_retention_disagreements':[i for i in sorted(both) if aa[i]['original_available']!=bb[i]['original_available']]}
    result['artifact_hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in run.glob('*.json*') if p.name!='metrics.json'}
    (run/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args();print(json.dumps(summarize(a.run),indent=2))
