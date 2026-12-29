#!/usr/bin/env python3
"""Owner-refined eligibility gate atop existing exact-source observation units.

Only A/B/C are model decisions. Processing failures stay technically pending;
they are never fabricated C labels. Historical classifiers remain unchanged.
"""
import copy,hashlib,json,re

VERSION='owner-abc-1.0'
SCHEMA={'type':'object','properties':{'decisions':{'type':'array','maxItems':256,'items':{'type':'object','properties':{'unit_id':{'type':'string','pattern':'^[A-Za-z0-9][A-Za-z0-9_.:-]{0,159}$'},'label':{'type':'string','enum':['A','B','C']}},'required':['unit_id','label'],'additionalProperties':False}}},'required':['decisions'],'additionalProperties':False}

def validate_units(request,units):
    text=request['review_text']
    if hashlib.sha256(text.encode()).hexdigest()!=request['review_sha256']:raise ValueError('source_hash_mismatch')
    if len(units)>256:raise ValueError('too_many_units')
    ids=set()
    for u in units:
        if not isinstance(u.get('unit_id'),str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,159}',u['unit_id']) or u['unit_id'] in ids:raise ValueError('invalid_or_duplicate_unit_id')
        ids.add(u['unit_id']);a,b=u['start'],u['end']
        if type(a)!=int or type(b)!=int or not 0<=a<b<=len(text):raise ValueError('invalid_source_span')
        if text[a:b]!=u['quote']:raise ValueError('source_quote_mismatch')

def units_from_observations(request,compiled):
    units=[]
    for o in compiled['statements']:
        e=o['source_evidence'];units.append(dict(unit_id=o['id'],start=e['start'],end=e['end'],quote=e['quote'],parent_statement_id=o['statement_id'],existing_observation=copy.deepcopy(o)))
    validate_units(request,units);return units

def units_from_audit(record):
    units=[dict(unit_id=o['segment_id'],start=o['start_codepoint'],end=o['end_codepoint'],quote=o['source_quote']) for o in record['human_audited_segments']]
    validate_units(record,units);return units

def model_input(request,units):
    validate_units(request,units)
    return dict(review_id=request['review_id'],review_text=request['review_text'],source_anchor=request.get('source_anchor'),units=[dict(unit_id=u['unit_id'],quote=u['quote']) for u in units])

def compile_labels(request,units,body):
    validate_units(request,units);known={u['unit_id'] for u in units};errors=[];labels={};decisions=[]
    if not isinstance(body,dict) or set(body)!={'decisions'} or not isinstance(body['decisions'],list):errors.append(dict(unit='envelope',reason='invalid_decision_envelope'))
    else:decisions=body['decisions']
    duplicates={d.get('unit_id') for d in decisions if isinstance(d,dict) and isinstance(d.get('unit_id'),str) and sum(isinstance(x,dict) and x.get('unit_id')==d.get('unit_id') for x in decisions)>1}
    for d in decisions:
        uid=d.get('unit_id') if isinstance(d,dict) else None
        if not isinstance(d,dict) or set(d)!={'unit_id','label'} or not isinstance(uid,str) or uid not in known or uid in duplicates or d.get('label') not in ['A','B','C']:
            errors.append(dict(unit='decision',unit_id=uid if isinstance(uid,str) else None,reason='invalid_unknown_duplicate_or_extra_fields'));continue
        labels[uid]=d['label']
    records=[]
    for u in units:
        label=labels.get(u['unit_id']);v=copy.deepcopy(u);v.update(label=label,processing_state='classified' if label else 'pending',route={'A':'useful','B':'support_context','C':'not_selected'}.get(label,'technical_hold'));records.append(v)
        if label is None:errors.append(dict(unit='decision',unit_id=u['unit_id'],reason='missing_valid_label'))
    return dict(version=VERSION,review_id=request['review_id'],units=records,errors=errors,status='valid' if not errors else 'partial' if labels else 'failure')

def passages(text,units):
    ranges=[]
    for u in sorted(units,key=lambda u:(u['start'],u['end'])):
        if ranges and u['start']<=ranges[-1][1]:ranges[-1][1]=max(ranges[-1][1],u['end'])
        else:ranges.append([u['start'],u['end']])
    return [dict(start=a,end=b,quote=text[a:b]) for a,b in ranges]

def assemble(request,compiled):
    groups={label:[u for u in compiled['units'] if u['label']==label] for label in ['A','B','C',None]};text=request['review_text']
    return dict(version=VERSION,review_id=request['review_id'],source_review_text=text,source_sha256=request['review_sha256'],source_preserved=True,useful_units=groups['A'],context_units=groups['B'],noncontributing_units=groups['C'],pending_units=groups[None],original_useful_passages=passages(text,groups['A']),support_context_passages=passages(text,groups['B']),full_review_context=text,eligible_for_linked_processing=bool(groups['A']),linked_processing_state='not_run',descriptor_mapping_state='not_run',mapping_missing_is_zero=False,training_admitted=False,review_targets=False,target_identity_verified=False)

def downstream_input(request,compiled):
    c=assemble(request,compiled)
    # No invented causal/target links: B supports interpretation via full context.
    return dict(review_id=request['review_id'],review_text=c['full_review_context'],useful_units=[dict(unit_id=u['unit_id'],quote=u['quote']) for u in c['useful_units']],support_units=[dict(unit_id=u['unit_id'],quote=u['quote']) for u in c['context_units']],eligibility_version=VERSION,extraction_scope='Extract useful claims from useful_units; support_units/full review may explain them, not silently promote B/C or invent links.',target_identity_verified=False)

def audit_fingerprint(audit):
    payload=[dict(review_id=r['review_id'],sha=r['review_sha256'],units=[dict(unit_id=o['segment_id'],start=o['start_codepoint'],end=o['end_codepoint'],label=o['human_label']) for o in r['human_audited_segments']]) for r in audit['records']]
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
