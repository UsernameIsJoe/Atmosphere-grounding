#!/usr/bin/env python3
"""Mechanical and yield summary for the frozen additional-review comparison.

No semantic-accuracy score is inferred from schema validity or known detectors.
"""
import argparse,collections,json,statistics
from pathlib import Path
from targeted_review_repair import guard_linked
from linked_review_v0_2 import assemble

def analyze(run,requests,output):
    output.mkdir(parents=True,exist_ok=True);rows=json.loads((run/'outcomes.json').read_text());byid={r['review_id']:r for r in requests};summary={};detail=[]
    for arm in ['baseline','revised']:
        rr=[r for r in rows if r['arm']==arm];raw=[json.loads(l) for l in (run/'fresh'/arm/'raw.jsonl').read_text().splitlines()];reasons=collections.Counter();errors=collections.Counter();scopes=collections.Counter()
        for row in rr:
            for e in row.get('linked_errors',[]):errors[e['error']]+=1
            for d in row.get('scope_decisions',[]):scopes[d]+=1
            dest=run/'fresh'/arm/row['review_id'];lp=dest/'linked.json';record=dict(review_id=row['review_id'],arm=arm,scope_status=row['scope_status'],linked_status=row['linked_status'],original_available=row['original_available'],guarded_linked_available=row['guarded_linked_available'])
            if lp.exists():
                r=byid[row['review_id']];s=json.loads((dest/'scope.json').read_text());l=json.loads(lp.read_text());g,a=guard_linked(r,l);c=assemble(r,s,l);gc=assemble(r,s,g);assert c['original_passages']==gc['original_passages'];assert gc==json.loads((dest/'guarded_candidate_inputs.json').read_text());reasons.update(x['reason'] for x in a);record['quarantine']=[{k:v for k,v in x.items() if k!='record'} for x in a]
            detail.append(record)
        stats=dict(reviews=len(rr),scope_calls=sum(x['stage']=='scope' for x in raw),scope_full=sum(r['scope_status']=='valid' for r in rr),scope_decisions=dict(scopes),linked_calls=sum(x['stage']=='linked' for x in raw),linked_full=sum(r['linked_status']=='valid' for r in rr),linked_partial=sum(r['linked_status']=='partial' for r in rr),linked_skipped=sum(r['linked_status']=='skipped' for r in rr),original_available=sum(r['original_available'] for r in rr),linked_available=sum(r['linked_available'] for r in rr),guarded_linked_available=sum(r['guarded_linked_available'] for r in rr),claims_before=sum(r['claims_before'] for r in rr),claims_after=sum(r['claims_after'] for r in rr),maps_before=sum(r['maps_before'] for r in rr),maps_after=sum(r['maps_after'] for r in rr),quarantine_reasons=dict(reasons),linked_errors=dict(errors),transport_errors=sum('transport_error' in r for r in raw),truncations=sum(r.get('ollama_response',{}).get('done_reason')=='length' for r in raw),generated_tokens=sum(r.get('ollama_response',{}).get('eval_count',0) for r in raw),total_call_seconds=round(sum(r['seconds'] for r in raw),3))
        for stage in ['scope','linked']:
            times=[r['seconds'] for r in raw if r['stage']==stage];stats['median_'+stage+'_seconds']=round(statistics.median(times),3) if times else None
        summary[arm]=stats
    a={r['review_id']:r for r in rows if r['arm']=='baseline'};b={r['review_id']:r for r in rows if r['arm']=='revised'};both=set(a)&set(b);retained=[i for i in both if a[i]['original_available'] and b[i]['original_available']]
    paired=dict(reviews=len(both),mutually_retained=len(retained),retention_disagreements=[i for i in sorted(both) if a[i]['original_available']!=b[i]['original_available']],mutually_retained_full_linked_contracts={arm:sum(data[i]['linked_status']=='valid' for i in retained) for arm,data in [('baseline',a),('revised',b)]})
    result=dict(state='completed' if (run/'COMPLETE.json').exists() else 'partial',models='Same verified27B bundle; no between-case prompt tuning',semantic_accuracy='Not established; no independent human semantic references',cohort='16 additional reviews, outside recent16 test IDs; earlier mechanical/fixture exposure possible',summaries=summary,paired=paired,detail=detail)
    (output/'metrics.json').write_text(json.dumps(result,indent=2)+'\n');return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=analyze(a.run,[json.loads(l) for l in a.requests.read_text().splitlines()],a.output);print(json.dumps(dict(summaries=r['summaries'],paired=r['paired']),indent=2))
