#!/usr/bin/env python3
"""V0.2.2 targeted prompt repair plus a separate conservative admission stage.

The guards are explicit, limited lexical necessary conditions, NOT a semantic
validator or approved descriptor catalogue. Unmatched mappings remain pending
in the audit record. They are never replaced with another guessed category.
"""
import copy,json,re

REVISION='linked-reviews-0.2.2-targeted-diagnostic'
GUARD_REVISION='linked-reviews-0.2.2-admission-2'
ENTITY_TERMS={
 'vegetation':r'tree|trees|grass|grassy|plant|plants|planting|plantings|vegetation|bush|bushes|shrub|shrubs|flower|flowers|lawn|lawns',
 'water':r'water|river|rivers|pond|ponds|lake|lakes|fountain|fountains|stream|streams|creek|creeks',
 'buildings_frontage':r'building|buildings|facade|facades|façade|façades|storefront|storefronts|frontage|house|houses|shop|shops|store|stores|community\s+cent(?:er|re)',
 'pedestrian_infrastructure':r'path|paths|pathway|pathways|sidewalk|sidewalks|pavement|pavements|crossing|crossings|crosswalk|crosswalks|walkway|walkways|trail|trails',
 'furnishings_amenities':r'bench|benches|seat|seats|seating|playground|playgrounds|equipment|swing|swings|slide|slides|bin|bins|bathroom|bathrooms|restroom|restrooms|toilet|toilets|court|courts|goal|goals|table|tables|amenity|amenities|facility|facilities',
 'people':r'people|person|persons|child|children|kid|kids|adult|adults|visitor|visitors|crowd|crowds|crowded|pedestrian|pedestrians|family|families|neighbor|neighbors|neighbour|neighbours|folks',
 'vehicles':r'car|cars|bus|buses|truck|trucks|bicycle|bicycles|bike|bikes|vehicle|vehicles|van|vans|motorcycle|motorcycles'}
ANIMALS=r'dog|dogs|pupper|puppers|puppy|puppies|cat|cats|animal|animals|bird|birds'
SETTING=r'park|parks|playground|playgrounds|place|places|space|spaces|setting|settings|venue|venues|facility|facilities|building|buildings|center|centre|court|courts|field|fields|neighborhood|neighbourhood|street|streets|here'
EVENT=r'event|events|party|parties|concert|concerts|festival|festivals|performance|performances'
SLOGAN=r'human\s+race|humanity|world\s+peace|one\s+life|1\s+life'
EVENT_APPRAISAL=r'(?:nice|great|good|lovely|wonderful|fun|amazing|enjoyable|awesome|enjoy(?:ed|ing)?)\s+(?:(?:the|an?|this|that|very)\s+)*(?:'+EVENT+r')'

def has(pattern,text):
    return re.search(r'\b(?:'+pattern+r')\b',text,re.I) is not None

SCOPE_ADD='''
TARGETED REPAIR: decide the SUBJECT of praise, not just whether it is positive.
An isolated enjoyable event/employee interaction with no setting/use description
is unrelated; a recurring event as a use of a setting can be retained. A mixed
review retains useful setting content; do not admit its unrelated praise as a
setting claim. Another named place or commercial site is not automatically
irrelevant: preserve meaningful environmental/use descriptions and distinct
referents; prices/service alone do not establish a physical setting observation.
Do not exclude a review solely because it discusses another listing. Preserve
standalone targeted place appraisal and recommendations without inventing visits.
'''
LINKED_ADD='''
TARGETED REPAIR: use TWO SEPARATE decisions, in this order.
1. Extract supported statements, referents, local qualifiers and links. Ask what
each claim actually concerns. Event enjoyment is not setting atmosphere. Keep a
reported recurring activity as activity_use, without converting its enjoyment
into place emotion. A general slogan about humanity/life is not a feeling about
the source setting. If target support is missing, use an unresolved referent or
omit only that claim; keep neighboring valid statements. Do not infer feelings
from positive place adjectives. Experiencer evidence is null on non-feeling claims.
2. Independently consider optional descriptor membership for each retained claim.
Require an explicit environmental ENTITY in that claim, not an inferred object
from the review's general topic. People means humans, never pets/animals. A field
is not known to be vegetation without grass/plant wording. Activity suitability,
event popularity, prices and emotional adjectives do not measure visible entities.
Use descriptor_mentions:[] for unmapped subjects; KEEP their useful statements.
An empty descriptor list is a successful abstention, not a failed extraction.
Preserve absence and uncertainty: an explicitly absent entity can still be
mentioned; lack of mention is not absence. Preserve explicit people, vegetation,
amenities and other well-supported membership rather than suppressing all maps.
Keep exact source quotes. Use occurrence:null for unique quotations; occurrence
is the repeat index of THAT quotation, never a passage/claim sequence number.
Only include links whose source quote covers both endpoint quotes. Claims need
not have links. Preserve genuine contrast, time/frequency and other-place targets.
'''

def revised_protocol(baseline):
    value=copy.deepcopy(baseline);value['revision']=REVISION
    marker='\nOUTPUT SCHEMA (field meanings and required JSON structure):\n'
    for stage,extra in [('scope',SCOPE_ADD),('linked',LINKED_ADD)]:
        before,after=value['prompts'][stage].split(marker)
        value['prompts'][stage]=before+extra+marker+after
        assert json.loads(after)==value['schemas'][stage]
    return value

def guard_linked(request,compiled):
    """Quarantine local mappings/claims; never edit source, scopes or claim wording."""
    result=copy.deepcopy(compiled);audit=[]
    for passage in result['passage_results']:
        kept=[];removed=set()
        for claim in passage['claims']:
            quote=claim['evidence']['quote'];reason=None
            if claim['kind']=='atmosphere_appraisal' and has(EVENT_APPRAISAL,quote) and not has(SETTING,quote):
                reason='event_subject_without_setting_support'
            if claim['kind']=='personal_feeling' and has(SLOGAN,quote) and not has(SETTING,quote):
                reason='general_slogan_without_setting_target'
            if reason:
                audit.append(dict(unit='claim',passage_id=passage['passage_id'],claim_id=claim['id'],reason=reason,record=claim));removed.add(claim['id']);continue
            accepted=[]
            for mention in claim['descriptor_mentions']:
                group=mention['entity_group'];condition=(mention.get('condition_evidence') or {}).get('quote','');why=None
                if not has(ENTITY_TERMS[group],quote):why='no_explicit_entity_anchor_in_claim'
                if group=='people' and has(ANIMALS,condition or quote) and not has(ENTITY_TERMS['people'],condition or quote):
                    why='animal_subject_is_not_people'
                if why:audit.append(dict(unit='descriptor',passage_id=passage['passage_id'],claim_id=claim['id'],reason=why,record=mention))
                else:accepted.append(mention)
            claim['descriptor_mentions']=accepted;kept.append(claim)
        passage['claims']=kept
        links=[]
        for link in passage['links']:
            if link['from_claim'] in removed or link['to_claim'] in removed:
                audit.append(dict(unit='link',passage_id=passage['passage_id'],reason='quarantined_claim_endpoint',record=link))
            else:links.append(link)
        passage['links']=links
        if not kept and passage['status']=='extracted':passage['status']='unresolved'
    result['admission_revision']=GUARD_REVISION
    return result,audit
