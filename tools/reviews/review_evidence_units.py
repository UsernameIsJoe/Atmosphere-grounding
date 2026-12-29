#!/usr/bin/env python3
"""Deterministic exact deduplication and within-review source-evidence grouping.

Different roles, targets, qualifiers, polarity and modalities are retained.
Groups are provenance/dependence metadata, not proof of semantic correctness,
embedding weights, or independent review counts.
"""
import copy,json

VERSION='review-evidence-units-1.0'

def normalize(compiled):
    value=copy.deepcopy(compiled);refs={r['id']:r for r in value['referents']};kept=[];aliases=copy.deepcopy(value.get('observation_aliases',{}));seen={};audit=[]
    for observation in value['statements']:
        semantic=copy.deepcopy(observation);oid=semantic.pop('id');rid=semantic.pop('referent_id');semantic.pop('source_evidence_unit_id',None)
        if rid is None:target=None
        else:
            ref=refs[rid];name=ref.get('name_span')
            # Unnamed implicit targets stay distinct; do not merge unknown places.
            target=dict(relation=ref['relation'],name=(name.get('start'),name.get('end')) if name else None,implicit_id=rid if ref['relation'] not in ['source_setting','other_named_setting'] else None)
        semantic['target_identity']=target;key=json.dumps(semantic,sort_keys=True,separators=(',',':'))
        if key in seen:
            aliases[oid]=seen[key];audit.append(dict(unit='exact_duplicate_observation',removed_id=oid,canonical_id=seen[key]))
        else:
            seen[key]=oid;aliases[oid]=oid;kept.append(observation)
    links=[];link_seen=set()
    for link in value['links']:
        item=copy.deepcopy(link);item['from_observation']=aliases[item['from_observation']];item['to_observation']=aliases[item['to_observation']]
        if item['from_observation']==item['to_observation']:
            audit.append(dict(unit='self_link_after_exact_merge',record=link));continue
        key=json.dumps(item,sort_keys=True,separators=(',',':'))
        if key in link_seen:audit.append(dict(unit='exact_duplicate_link',record=link));continue
        link_seen.add(key);links.append(item)
    units={}
    for o in kept:
        ev=o['source_evidence'];key=(ev['start'],ev['end']);units.setdefault(key,dict(start=ev['start'],end=ev['end'],quote=ev['quote'],observation_ids=[],referent_ids=[],claim_kinds=[]));u=units[key];u['observation_ids'].append(o['id']);u['referent_ids'].append(o['referent_id']);u['claim_kinds'].append(o['claim_kind'])
    output=[]
    for i,key in enumerate(sorted(units)):
        u=units[key];u['id']='e'+str(i);u['referent_ids']=list(dict.fromkeys(u['referent_ids']));u['claim_kinds']=list(dict.fromkeys(u['claim_kinds']));u['shared_across_targets']=len(u['referent_ids'])>1;u['shared_across_roles']=len(u['claim_kinds'])>1;u['independent_review_count']=1;output.append(u)
        for o in kept:
            if (o['source_evidence']['start'],o['source_evidence']['end'])==key:o['source_evidence_unit_id']=u['id']
    value.update(statements=kept,links=links,evidence_units=output,observation_aliases=aliases,normalization_version=VERSION,
        evidence_group_semantics='Shared exact source span within one review; distinct meanings/targets retained; not independent reviews or a numeric pooling rule')
    return value,audit
