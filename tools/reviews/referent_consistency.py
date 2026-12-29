#!/usr/bin/env python3
"""Canonical target relations and conservative admission of name-only claims.

This establishes structural consistency, not the truth of a place identity.
Legacy adaptation is deterministic replay, never a new-model test.
"""
import copy
from jsonschema import Draft202012Validator
from commercial_review_refinement import SCHEMA as BASE_SCHEMA,OBSERVATION,commercial_route
from atomic_statement_observations import classify as compile_atomic,assemble as assemble_atomic
from review_evidence_units import normalize

VERSION='statement-first-0.3.4-referent-consistency'
SCHEMA=copy.deepcopy(BASE_SCHEMA)
item=SCHEMA['properties']['observations']['items']
del item['properties']['relation_to_source']
item['required'].remove('relation_to_source')
INSTRUCTION='''
TARGET CONTRACT OVERRIDE: Do not output relation_to_source on observations.
The host derives it from the referent table. A token span matching a name does
not prove that the fragment denotes a distinct setting. Unclear referents stay
unresolved. Environmental description requires a supported feature/condition,
not merely a copied name; preserve name-only fragments as unresolved context.
Do not rewrite damaged text or invent setting identities from capitalization.
'''

def adapt_legacy(body):
    result=copy.deepcopy(body)
    for o in result['observations']:o.pop('relation_to_source',None)
    return result

def classify(request,part,body):
    Draft202012Validator(SCHEMA).validate(body)
    canonical=copy.deepcopy(body);refs={r['id']:r['relation'] for r in canonical['referents']};refs['r0']='source_setting';audit=[]
    for o in canonical['observations']:
        rid=o['referent_id']
        if rid is not None:relation=refs.get(rid,'unresolved')
        elif o['attribution_basis']=='not_setting':relation='not_setting'
        else:relation='unresolved'
        o['relation_to_source']=relation
        audit.append(dict(unit='derived_relation',observation_id=o['id'],referent_id=rid,relation=relation))
    compiled=compile_atomic(request,part,canonical,observation_schema=OBSERVATION,route_fn=commercial_route)
    lookup={r['id']:r for r in compiled['referents']}
    for o in compiled['statements']:
        ref=lookup.get(o['referent_id']);name=ref.get('name_span') if ref else None;ev=o['source_evidence']
        if (o['route']=='retain_setting_candidate' and o['claim_kind']=='environmental_description'
            and ref['relation']=='other_named_setting' and name
            and name['start']<=ev['start']<ev['end']<=name['end']):
            o['route']='hold_unresolved';o['referent_admission_state']='name_only_no_feature_or_condition'
            audit.append(dict(unit='held_name_only_description',observation_id=o['id'],referent_id=o['referent_id'],previous_route='retain_setting_candidate'))
    by_id={o['id']:o for o in compiled['statements']}
    for link in compiled['links']:
        link['setting_candidate']=all(by_id[link[k]]['route']=='retain_setting_candidate' for k in ['from_observation','to_observation']) and link['relation']!='unresolved'
    compiled['version']=VERSION;result,normalization=normalize(compiled)
    return result,audit+normalization

def assemble(request,part,result):
    value=assemble_atomic(request,part,result);value['version']=VERSION
    value['source_scope_state']='canonical_referents_name_only_guard_not_independently_validated'
    return value
