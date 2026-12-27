#!/usr/bin/env python3
"""V0.2 two-stage review contract with independent original text and local quarantine.

LLM response bodies are source-correlated by the runner, never trusted to assign
review IDs. Requires jsonschema; no network/model calls are made by this module.
"""
import argparse
import copy
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from linked_review import ContractError, resolve_quote, sha

ROOT = Path(__file__).resolve().parents[2]
VERSION = 'linked-reviews-0.2.0'
COMPONENTS = json.loads((ROOT/'configs/reviews/review_v0_2_components.json').read_text())


def need(ok, message):
    if not ok:
        raise ContractError(message)


def check(kind, value):
    errors = list(Draft202012Validator(COMPONENTS[kind]).iter_errors(value))
    need(not errors, 'schema:' + '; '.join(e.message for e in errors[:3]))


def identity(request, envelope):
    need(sha(request['review_text']) == request['review_sha256'], 'input_hash_mismatch')
    need(envelope.get('codebook_version') == VERSION, 'version_mismatch')
    need(envelope.get('review_id') == request['review_id'], 'review_id_mismatch')
    need(envelope.get('review_sha256') == request['review_sha256'], 'response_hash_mismatch')
    need(type(envelope.get('response')) is dict, 'response_not_object')
    return envelope['response']


def wrap(request, response):
    return dict(codebook_version=VERSION,review_id=request['review_id'],
                review_sha256=request['review_sha256'],response=response)


def inside(inner, outer):
    return outer['start'] <= inner['start'] < inner['end'] <= outer['end']


def span(text, evidence, passage=None):
    result = resolve_quote(text,evidence)
    if passage is not None:
        need(inside(result,passage),'evidence_outside_retained_passage')
    return result


def duplicate_ids(rows, field='id'):
    ids=[r.get(field) for r in rows if isinstance(r,dict) and isinstance(r.get(field),str)]
    return {i for i in ids if ids.count(i)>1}


def validate_scope(request, envelope):
    body=identity(request,envelope);text=request['review_text']
    need(set(body)=={'passages'} and isinstance(body['passages'],list),'scope_envelope_shape')
    need(len(body['passages'])<=32,'scope_limit')
    duplicates=duplicate_ids(body['passages']);valid=[];errors=[]
    for index,raw in enumerate(body['passages']):
        try:
            check('passage',raw);need(raw['id'] not in duplicates,'duplicate_passage_id')
            compiled=copy.deepcopy(raw);compiled['evidence']=span(text,raw['evidence'])
            basis=raw['basis'];decision=raw['decision']
            need((decision=='retain' and basis in ['place_description','place_use','targeted_appraisal','reported_experience','mixed_context']) or
                 (decision=='exclude_unrelated' and basis=='unrelated_private_or_service') or
                 (decision=='hold_unresolved' and basis=='unresolved_target_or_meaning'),'decision_basis_mismatch')
            valid.append(compiled)
        except (ContractError,TypeError,KeyError) as exc:
            errors.append(dict(unit='passage',index=index,error=str(exc)))
    # Conflicting overlap invalidates only affected passages, not clear neighbors.
    overlap=set()
    for i,a in enumerate(valid):
        for b in valid[i+1:]:
            if max(a['evidence']['start'],b['evidence']['start'])<min(a['evidence']['end'],b['evidence']['end']):
                overlap.update([a['id'],b['id']])
    for pid in sorted(overlap):errors.append(dict(unit='passage',id=pid,error='overlapping_scope'))
    valid=[p for p in valid if p['id'] not in overlap]
    covered=set()
    for p in valid:covered.update(range(p['evidence']['start'],p['evidence']['end']))
    missing=[i for i,ch in enumerate(text) if not ch.isspace() and i not in covered]
    if missing:errors.append(dict(unit='scope',error='unaccounted_source_characters',count=len(missing)))
    return dict(codebook_version=VERSION,review_id=request['review_id'],review_sha256=request['review_sha256'],
                passages=sorted(valid,key=lambda p:p['evidence']['start']),errors=errors,
                status='valid' if not errors else 'partial',unaccounted_nonspace_characters=len(missing))


def validate_linked(request, scope, envelope):
    body=identity(request,envelope);text=request['review_text']
    need(scope['review_id']==request['review_id'] and scope['review_sha256']==request['review_sha256'],'scope_identity_mismatch')
    need(set(body)=={'passage_results'} and isinstance(body['passage_results'],list),'linked_envelope_shape')
    need(len(body['passage_results'])<=32,'linked_limit')
    accepted={p['id']:p for p in scope['passages'] if p['decision']=='retain'}
    duplicates=duplicate_ids(body['passage_results'],'passage_id');results=[];errors=[];observed=set()
    for index,raw in enumerate(body['passage_results']):
        pid=raw.get('passage_id') if isinstance(raw,dict) else None
        try:
            need(isinstance(raw,dict) and set(raw)=={'passage_id','status','referents','claims','links'},'passage_result_shape')
            need(pid in accepted and pid not in duplicates,'unknown_or_duplicate_retained_passage')
            need(raw['status'] in ['extracted','no_supported_claim','unresolved'],'bad_result_status')
            need(all(isinstance(raw[k],list) for k in ['referents','claims','links']),'result_arrays')
            need(len(raw['referents'])<=12 and len(raw['claims'])<=32 and len(raw['links'])<=32,'result_limits')
            need((raw['status']=='extracted' and bool(raw['claims'])) or
                 (raw['status']!='extracted' and not raw['claims'] and not raw['links']),'result_status_content')
            observed.add(pid);passage=accepted[pid]['evidence'];refs={};claims={};links=[]
            dups=duplicate_ids(raw['referents'])
            for ref in raw['referents']:
                try:
                    check('referent',ref);need(ref['id'] not in dups,'duplicate_referent_id')
                    item=copy.deepcopy(ref)
                    if ref['name_evidence'] is not None:item['name_evidence']=span(text,ref['name_evidence'])
                    need(ref['relation_to_anchor']!='other_named_setting' or ref['name_evidence'] is not None,'named_other_missing_name')
                    refs[ref['id']]=item
                except (ContractError,TypeError,KeyError) as exc:errors.append(dict(unit='referent',passage_id=pid,error=str(exc)))
            dups=duplicate_ids(raw['claims'])
            for claim in raw['claims']:
                try:
                    check('claim',claim);need(claim['id'] not in dups,'duplicate_claim_id')
                    need(claim['referent_id'] in refs,'dangling_claim_referent')
                    item=copy.deepcopy(claim);item['evidence']=span(text,claim['evidence'],passage)
                    if item['experiencer_evidence'] is not None:
                        need(claim['kind']=='personal_feeling','experiencer_on_nonfeeling')
                        item['experiencer_evidence']=span(text,claim['experiencer_evidence'])
                    for qualifier in item['qualifiers']:
                        qualifier['evidence']=span(text,qualifier['evidence'],passage)
                    for mention in item['descriptor_mentions']:
                        if mention['condition_evidence'] is not None:
                            mention['condition_evidence']=span(text,mention['condition_evidence'],passage)
                        mention.update(catalogue_ref=None,mapping_state='pending')
                    claims[item['id']]=item
                except (ContractError,TypeError,KeyError) as exc:errors.append(dict(unit='claim',passage_id=pid,id=claim.get('id') if isinstance(claim,dict) else None,error=str(exc)))
            for link in raw['links']:
                try:
                    check('link',link)
                    a,b=link['from_claim'],link['to_claim'];need(a in claims and b in claims and a!=b,'dangling_or_self_link')
                    item=copy.deepcopy(link);item['evidence']=span(text,link['evidence'],passage)
                    need(inside(claims[a]['evidence'],item['evidence']) and inside(claims[b]['evidence'],item['evidence']),'link_does_not_cover_endpoints')
                    links.append(item)
                except (ContractError,TypeError,KeyError) as exc:errors.append(dict(unit='link',passage_id=pid,error=str(exc)))
            results.append(dict(passage_id=pid,status=raw['status'],referents=list(refs.values()),claims=list(claims.values()),links=links))
        except (ContractError,TypeError,KeyError) as exc:errors.append(dict(unit='passage_result',index=index,passage_id=pid,error=str(exc)))
    for pid in sorted(set(accepted)-observed):errors.append(dict(unit='passage_result',passage_id=pid,error='missing_result'))
    return dict(codebook_version=VERSION,review_id=request['review_id'],review_sha256=request['review_sha256'],
                passage_results=results,errors=errors,status='valid' if not errors else 'partial')


def assemble(request, scope, linked=None, linked_failure=None):
    need(scope['review_id']==request['review_id'] and scope['review_sha256']==sha(request['review_text']),'assembly_scope_identity')
    retained={p['id']:p for p in scope['passages'] if p['decision']=='retain'}
    original=[p['evidence'] for p in retained.values()]
    frames=[];routing=[];withheld=[]
    if linked is not None:
        need(linked['review_id']==request['review_id'] and linked['review_sha256']==scope['review_sha256'],'assembly_linked_identity')
        for result in linked['passage_results']:
            pid=result['passage_id'];refs={r['id']:r for r in result['referents']}
            usable=[c for c in result['claims'] if refs[c['referent_id']]['relation_to_anchor']!='unresolved']
            for c in result['claims']:
                if c not in usable:withheld.append(dict(passage_id=pid,claim_id=c['id'],reason='unresolved_referent'))
            if not usable:continue
            used_refs={c['referent_id'] for c in usable};rn={i:f'r{k}' for k,i in enumerate(refs) if i in used_refs}
            cn={c['id']:f'c{k}' for k,c in enumerate(usable)}
            frame=dict(passage=retained[pid]['evidence']['quote'],referents=[],claims=[],links=[])
            for rid in rn:
                ref=refs[rid];item=dict(id=rn[rid],target=ref['relation_to_anchor'],setting=ref['setting_kind'])
                if ref['name_evidence']:item['name']=ref['name_evidence']['quote']
                frame['referents'].append(item)
            for claim in usable:
                item=dict(id=cn[claim['id']],target=rn[claim['referent_id']],kind=claim['kind'],text=claim['evidence']['quote'])
                if claim['experiencer_evidence']:item['experiencer']=claim['experiencer_evidence']['quote']
                if claim['qualifiers']:item['qualifiers']=[dict(kind=q['kind'],text=q['evidence']['quote']) for q in claim['qualifiers']]
                frame['claims'].append(item)
                for mention in claim['descriptor_mentions']:
                    routing.append(dict(passage_id=pid,claim_id=claim['id'],referent_id=claim['referent_id'],
                                        relation_to_anchor=refs[claim['referent_id']]['relation_to_anchor'],
                                        **mention,location_membership='pending',routed_to_location=False))
            for link in result['links']:
                if link['from_claim'] in cn and link['to_claim'] in cn and link['type']!='unresolved':
                    frame['links'].append(dict(source=cn[link['from_claim']],target=cn[link['to_claim']],type=link['type'],evidence=link['evidence']['quote']))
            frames.append(json.dumps(frame,ensure_ascii=False,sort_keys=True,separators=(',',':')))
    return dict(codebook_version=VERSION,review_id=request['review_id'],original_passages=original,
                linked_statement_texts=frames,descriptor_candidates=routing,withheld_claims=withheld,
                original_available=bool(original),linked_available=bool(frames),linked_failure=linked_failure,
                training_admitted=False,scope_semantics='not_independently_validated',
                note='Candidate texts only; no embeddings, measured image attributes or final location membership')


def load_requests(path):
    rows=[json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    need(len({r['review_id'] for r in rows})==len(rows),'duplicate_input_review')
    for row in rows:
        need(sha(row['review_text'])==row['review_sha256'],'request_hash_mismatch')
        row['codebook_version']=VERSION
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--request',type=Path,required=True)
    p.add_argument('--scope',type=Path,required=True);p.add_argument('--linked',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();request=json.loads(a.request.read_text());scope=validate_scope(request,json.loads(a.scope.read_text()))
    linked=None;failure=None
    if a.linked:
        try:linked=validate_linked(request,scope,json.loads(a.linked.read_text()))
        except (ContractError,json.JSONDecodeError) as exc:failure=str(exc)
    output=assemble(request,scope,linked,failure);a.output.mkdir(parents=True,exist_ok=True)
    for name,data in [('scope',scope),('linked',linked),('candidate_inputs',output)]:
        (a.output/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(original=output['original_available'],linked=output['linked_available'],scope_errors=len(scope['errors']),linked_errors=len(linked['errors']) if linked else None)))

# Scope-selector interface amendment: the model chooses source-owned passage IDs.
# Initial quote/occurrence results remain separate and are never overwritten.
def scope_from_selections(request, candidates, decision_body):
    need(isinstance(decision_body,dict) and set(decision_body)=={'passage_decisions'},'selector_envelope_shape')
    rows=decision_body['passage_decisions'];need(isinstance(rows,list) and len(rows)<=32,'selector_limit')
    known={p['id']:p for p in candidates};need(len(known)==len(candidates),'duplicate_candidate_id')
    need(not duplicate_ids(rows,'passage_id'),'duplicate_selected_id')
    need({r.get('passage_id') for r in rows if isinstance(r,dict)}==set(known),'selector_missing_or_unknown_id')
    passages=[]
    for row in rows:
        need(isinstance(row,dict) and set(row)=={'passage_id','decision','basis','reason'},'selector_record_shape')
        candidate=known[row['passage_id']];ev=candidate['evidence']
        # Source spans are supplied by the caller, never generated by the model.
        need(request['review_text'][ev['start']:ev['end']]==ev['quote'],'candidate_span_mismatch')
        matches=[];at=request['review_text'].find(ev['quote'])
        while at>=0:
            matches.append(at);at=request['review_text'].find(ev['quote'],at+1)
        need(ev['start'] in matches,'candidate_not_in_source')
        evidence=dict(quote=ev['quote'],occurrence=None if len(matches)==1 else matches.index(ev['start']))
        passages.append(dict(id=row['passage_id'],evidence=evidence,decision=row['decision'],basis=row['basis'],reason=row['reason']))
    return validate_scope(request,wrap(request,dict(passages=passages)))


if __name__=='__main__':main()
