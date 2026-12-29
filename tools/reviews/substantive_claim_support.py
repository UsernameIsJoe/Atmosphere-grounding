#!/usr/bin/env python3
"""Source-backed content admission; semantic support categories are model claims.

Host checks prove span consistency, not correctness of the support category.
Preserve unsupported observations and original text rather than discarding them.
"""
import copy
from jsonschema import Draft202012Validator
from referent_consistency import SCHEMA as BASE_SCHEMA,INSTRUCTION as TARGET_INSTRUCTION,classify as compile_referents,assemble as base_assemble
from statement_first_review import obj,enum,RANGE,span,tokens

VERSION='statement-first-0.3.5-substantive-support'
SUPPORT=obj(dict(kind=enum(['physical_feature','physical_condition','physical_presence','use_or_access','appraisal_only','name_only','unresolved','not_required']),span=dict(anyOf=[RANGE,dict(type='null')])))
SCHEMA=copy.deepcopy(BASE_SCHEMA);item=SCHEMA['properties']['observations']['items'];item['properties']['claim_support']=SUPPORT;item['required'].append('claim_support')
INSTRUCTION=TARGET_INSTRUCTION+'''
SUBSTANTIVE CLAIM SUPPORT:
Return claim_support for every observation. For environmental_description,
identify an exact source span expressing the feature, condition or actual
presence being asserted. The support span must lie inside the observation and,
for a named-place target, outside its name span. Merely extending a name span
with evaluative wording does not supply a physical description. Reputation,
praise, beauty and status appraisals are appraisal_only unless a separately
stated physical feature/condition/presence is supported. A copied name alone is
name_only. No supported descriptive content means unresolved, not an invented
feature. Do not treat any adjective as automatically physical or nonphysical:
classify what it asserts. Physical conditions can legitimately be adjectival.
Use/activity and access are use_or_access, not counts or physical conditions.
Keep separate appraisals/feelings in their appropriate claim kinds. Do not
erase meaningful standalone feelings, activity/use, staff/event context or
uncertainty. Non-environmental observations may use not_required with null span.
Full review context remains available, but copying a listed name is not proof
of target identity. Preserve unresolved source information. No free-form
reasoning, confidence scores or descriptor mapping is requested.
'''

def classify(request,part,body):
    Draft202012Validator(SCHEMA).validate(body);legacy=copy.deepcopy(body);support={o['id']:o.pop('claim_support') for o in legacy['observations']};result,audit=compile_referents(request,part,legacy);tt=tokens(request['review_text']);refs={r['id']:r for r in result['referents']}
    for o in result['statements']:
        raw=support[o['id']];value=copy.deepcopy(raw);reason=None
        if raw['span'] is not None:
            try:
                value['span']=span(request['review_text'],tt,raw['span']);ev=o['source_evidence'];ss=value['span']
                if not ev['start']<=ss['start']<ss['end']<=ev['end']:raise ValueError('support_outside_observation')
            except Exception as exc:
                reason='invalid_support_span';result['errors'].append(dict(unit='claim_support',observation_id=o['id'],reason=str(exc)));value['span']=None
        o['claim_support']=value
        if o['route']=='retain_setting_candidate' and o['claim_kind']=='environmental_description':
            if value['kind'] not in ['physical_feature','physical_condition','physical_presence']:reason=reason or 'no_physical_content_support'
            elif value['span'] is None:reason=reason or 'missing_support_span'
            else:
                name=refs[o['referent_id']].get('name_span');ss=value['span']
                if name and max(name['start'],ss['start'])<min(name['end'],ss['end']):reason='support_overlaps_target_name'
            if reason:
                o['route']='hold_unresolved';o['referent_admission_state']=reason;audit.append(dict(unit='held_unsupported_description',observation_id=o['id'],reason=reason))
    lookup={o['id']:o for o in result['statements']}
    for link in result['links']:link['setting_candidate']=all(lookup[link[k]]['route']=='retain_setting_candidate' for k in ['from_observation','to_observation']) and link['relation']!='unresolved'
    result.update(version=VERSION,status='valid' if not result['errors'] else 'partial');return result,audit

def assemble(request,part,result):
    value=base_assemble(request,part,result);value.update(version=VERSION,source_scope_state='substantive_support_model_claims_not_independently_validated');return value
