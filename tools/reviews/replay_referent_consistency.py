#!/usr/bin/env python3
"""Replay cached responses through the revised contract; no inference."""
import argparse,collections,hashlib,json
from pathlib import Path
from referent_consistency import adapt_legacy,classify,assemble
from analyze_prompt_refinement import checks

def run(a):
    a.output.mkdir(parents=True,exist_ok=False);requests={r['review_id']:r for r in map(json.loads,a.requests.read_text().splitlines())};summary=dict(new_model_calls=0,legacy_response_adaptation=True,semantic_accuracy_estimated=False,arms={})
    for arm in ['commercial','sharp_examples_off','sharp_examples_on']:
        raw=list(map(json.loads,(a.cached/arm/'raw.jsonl').read_text().splitlines()));counts=collections.Counter();cs={};changed=[];auditcounts=collections.Counter()
        for rec in raw:
            rid=rec['review_id'];r=requests[rid];p=a.partitions/'results'/rid/'partition.json';part=json.loads(p.read_text());old=json.loads((a.cached/arm/'results'/rid/'subjects.json').read_text());body=json.loads(rec['ollama_response']['message']['content']);v,audit=classify(r,part,adapt_legacy(body));candidate=assemble(r,part,v);assert candidate['source_review_text']==r['review_text'];assert hashlib.sha256(r['review_text'].encode()).hexdigest()==r['review_sha256'];cs[rid]=candidate;counts[v['status']]+=1;auditcounts.update(x['unit'] for x in audit)
            before={o['id']:o for o in old['statements']};after={o['id']:o for o in v['statements']}
            for oid,o in after.items():
                if oid not in before or o['route']!=before[oid]['route']:
                    changed.append(dict(review_id=rid,observation_id=oid,before=before.get(oid,{}).get('route','quarantined'),after=o['route'],guard=o.get('referent_admission_state')))
            dest=a.output/arm/rid;dest.mkdir(parents=True);(dest/'subjects.json').write_text(json.dumps(v,indent=2)+'\n');(dest/'candidate_inputs.json').write_text(json.dumps(candidate,indent=2)+'\n');(dest/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
        summary['arms'][arm]=dict(reviews=len(raw),contracts=dict(counts),audit_counts=dict(auditcounts),route_changes=changed,known_development_checks=checks(cs))
    (a.output/'metrics.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cached',type=Path,required=True);p.add_argument('--requests',type=Path,required=True);p.add_argument('--partitions',type=Path,required=True);p.add_argument('--output',type=Path,required=True);run(p.parse_args())
