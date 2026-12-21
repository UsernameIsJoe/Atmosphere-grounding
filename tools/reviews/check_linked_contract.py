#!/usr/bin/env python3
"""Real-source contract fixtures and fault injection; not a semantic benchmark."""
import argparse
import copy
import json
from pathlib import Path

from linked_review import ROOT, VERSION, ContractError, candidate_texts, sha, validate_and_compile


def materialize(value, text):
    if isinstance(value, dict):
        if set(value) == {'start', 'end'}:
            start, end = value['start'], value['end']
            quote = text[start:end]
            positions = []
            at = text.find(quote)
            while at >= 0:
                positions.append(at)
                at = text.find(quote, at + 1)
            if start not in positions:
                raise ValueError('Recipe outside source')
            return {'quote': quote, 'occurrence': None if len(positions) == 1 else positions.index(start)}
        return {key: materialize(item, text) for key, item in value.items()}
    if isinstance(value, list):
        return [materialize(item, text) for item in value]
    return value


def run(sample, output):
    recipes_path = ROOT / 'configs/reviews/linked_review_v0_1_diagnostic_recipes.json'
    recipes = json.loads(recipes_path.read_text())
    rows = {row['source_record_hash']: row for records in json.loads(sample.read_text()).values() for row in records}
    checks = []
    fixtures = {}
    for recipe in recipes['cases']:
        row = rows[recipe['source_record_hash']]
        request = {'review_id': row['source_record_hash'], 'review_sha256': sha(row['text']), 'review_text': row['text']}
        response = {'codebook_version': VERSION, 'review_id': request['review_id'],
                    'review_sha256': request['review_sha256'],
                    'statements': [materialize(recipe['statement'], row['text'])], 'abstention_reason': None}
        record = validate_and_compile(request, response)
        candidate = candidate_texts(record)
        expected = 0 if recipe['case'] == 'unresolved_setting_withheld' else 1
        if len(candidate['linked_statement_texts']) != expected or candidate['training_admitted']:
            raise AssertionError('Serialization routing mismatch')
        # Full outputs contain source text and stay local; receipts below contain none.
        local = output / recipe['case'];local.mkdir(parents=True, exist_ok=True)
        (local / 'request.json').write_text(json.dumps(request, indent=2) + '\n')
        (local / 'illustrative_response.json').write_text(json.dumps(response, indent=2) + '\n')
        (local / 'validated_statements.json').write_text(json.dumps(record, indent=2) + '\n')
        (local / 'candidate_texts.json').write_text(json.dumps(candidate, indent=2) + '\n')
        checks.append({'check': recipe['case'], 'passed': True, 'source_record_hash': row['source_record_hash'],
                       'candidate_passages': len(candidate['original_passages']), 'candidate_linked_texts': expected})
        fixtures[recipe['case']] = (request, response, candidate)
    base_request, base_response, _ = fixtures['description_atmosphere_distinct']

    def reject(name, mutate):
        request, response = copy.deepcopy((base_request, base_response))
        mutate(request, response)
        try:
            validate_and_compile(request, response)
        except ContractError:
            checks.append({'check': name, 'passed': True, 'result': 'rejected'})
        else:
            raise AssertionError('Failed to reject ' + name)

    reject('invented_quote', lambda q, r: r['statements'][0]['claims'][0]['evidence'].update(quote='UNSUPPORTED QUOTE'))
    reject('changed_case_quote', lambda q, r: r['statements'][0]['claims'][0]['evidence'].update(quote='CLEAN'))
    reject('input_hash_tamper', lambda q, r: q.update(review_text=q['review_text'] + '!'))
    reject('wrong_review_id', lambda q, r: r.update(review_id='wrong'))
    reject('wrong_response_hash', lambda q, r: r.update(review_sha256='0' * 64))
    reject('dangling_referent', lambda q, r: r['statements'][0]['claims'][0].update(referent_id='r99'))
    reject('dangling_relation', lambda q, r: r['statements'][0]['relations'][0].update(to_claim='c99'))
    reject('relation_does_not_cover_endpoints', lambda q, r: r['statements'][0]['relations'][0].update(evidence={'quote': 'Clean', 'occurrence': None}))
    reject('duplicate_claim_id', lambda q, r: r['statements'][0]['claims'][1].update(id='c0'))
    reject('claim_outside_passage', lambda q, r: r['statements'][0].update(passage={'quote': 'Clean', 'occurrence': None}))
    reject('unapproved_descriptor', lambda q, r: r['statements'][0]['claims'][0].update(descriptor_tags=['lighting']))
    reject('emotion_score_not_in_contract', lambda q, r: r.update(emotion_score=0.9))
    reject('false_abstention', lambda q, r: r.update(abstention_reason='insufficient_context'))

    # Real repeated wording must not silently select its first source occurrence.
    request, response, _ = fixtures['comparison_other_target_kept']
    response = copy.deepcopy(response)
    response['statements'][0]['claims'][0]['evidence'] = {'quote': 'the', 'occurrence': None}
    try:
        validate_and_compile(request, response)
    except ContractError:
        checks.append({'check': 'ambiguous_quote', 'passed': True, 'result': 'rejected'})
    else:
        raise AssertionError('Ambiguous source quote accepted')

    request, response, baseline = fixtures['description_atmosphere_distinct']
    renamed = copy.deepcopy(response)
    s = renamed['statements'][0];s['id'] = 's9';s['referents'][0]['id'] = 'r9'
    for i, claim in enumerate(s['claims']):
        claim['id'] = f'c{i+10}';claim['referent_id'] = 'r9'
    for link in s['relations']:
        link['from_claim'] = f'c{int(link["from_claim"][1:])+10}'
        link['to_claim'] = f'c{int(link["to_claim"][1:])+10}'
    changed = candidate_texts(validate_and_compile(request, renamed))
    if changed['linked_statement_texts'] != baseline['linked_statement_texts']:
        raise AssertionError('Arbitrary extractor IDs changed model text')
    checks.append({'check': 'local_id_renumbering_invariance', 'passed': True})
    candidate = fixtures['comparison_other_target_kept'][2]
    routed = {r['claim_id'] for r in candidate['source_descriptor_membership']}
    if 'c2' in routed:
        raise AssertionError('Other-place claim routed as source attribute')
    checks.append({'check': 'other_place_not_source_attribute', 'passed': True})
    receipt = {'codebook_version': VERSION, 'sample_file_sha256': sha(sample.read_text()),
               'recipe_file_sha256': sha(recipes_path.read_text()), 'checks': checks,
               'passed': len(checks), 'failed': 0, 'authentic_source_reviews_used': 4,
               'illustration_author': 'assistant; no extraction model invoked',
               'semantic_accuracy': 'not_measured', 'model_calls': 0,
               'scope': 'Mechanical structure, provenance and routing only; diagnostic fault injections are not natural reviews or gold labels'}
    (output / 'contract_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sample', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args();args.output.mkdir(parents=True, exist_ok=True)
    result = run(args.sample, args.output)
    print(json.dumps({key: result[key] for key in ['passed', 'failed', 'authentic_source_reviews_used', 'model_calls', 'semantic_accuracy']}, indent=2))


if __name__ == '__main__':
    main()
