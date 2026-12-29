#!/usr/bin/env python3
"""One commercial-context typing arm; source partitions/model stay fixed."""
import copy,json
from atomic_statement_observations import SCHEMA as BASE_SCHEMA,OBSERVATION as BASE_OBSERVATION,PROMPT as BASE_PROMPT,classify as compile_atomic
from statement_first_review import route as base_route
from review_evidence_units import normalize

VERSION='statement-first-0.3.3-commercial-context'
SCHEMA=copy.deepcopy(BASE_SCHEMA);OBSERVATION=copy.deepcopy(BASE_OBSERVATION)
for schema in [SCHEMA['properties']['observations']['items'],OBSERVATION]:schema['properties']['claim_kind']['enum'].append('commercial_information')
BOUNDARY='''
COMMERCIAL-CONTEXT BOUNDARY:
Classify information by what the proposition actually asserts, not by the fact
that its subject is a business/place. commercial_information means non-spatial
transaction/product/value information: stated prices, affordability, deals,
specials or product quality. It may be useful context; it is NOT a physical or
spatial environmental description and does not establish a visual attribute.
Keep its exact source and appropriate business referent; do not discard the
review or neighboring setting/use statements. The host keeps it in context.
Staff/service evaluation remains service_appraisal. A physical storefront,
building/path condition or actual people/vehicle presence can still be an
environmental_description even at a commercial place. Mere occupation wording
does not imply service evaluation. Setting use and stated opening/access times
remain activity_use or contextual operational observations, not a price judgment.
Keep genuine place appraisals, reported feelings, negation, uncertainty and
capability distinct. Do not force every business-related statement into context.
Multiple targets/roles may share exact source evidence, but do not invent a
target association merely to duplicate a claim. Such sharing remains one source
evidence unit; the host handles exact duplicates, not the language model.
'''
PROMPT=BASE_PROMPT+BOUNDARY

def commercial_route(value):
    if value['claim_kind']=='commercial_information':return 'context_only'
    return base_route(value)

def classify(request,part,body):
    raw=compile_atomic(request,part,body,observation_schema=OBSERVATION,route_fn=commercial_route);raw['version']=VERSION;normalized,audit=normalize(raw)
    return raw,normalized,audit
