#!/usr/bin/env python3
"""Prepare extraction requests and validate/serialize linked-review candidates.

No model/API calls, embedding, target construction or training occur here.
Requires jsonschema. Source offsets are Python Unicode code-point indices.
"""
import argparse
import copy
import csv
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
VERSION = 'linked-reviews-0.1.0'
SCHEMA_PATH = ROOT / 'configs/reviews/linked_review_v0_1.schema.json'
PROMPT_PATH = ROOT / 'prompts/reviews/linked_review_v0_1.txt'


class ContractError(ValueError):
    pass


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def require(condition, message):
    if not condition:
        raise ContractError(message)


def resolve_quote(text, evidence):
    quote = evidence['quote']
    starts = []
    cursor = 0
    while True:
        found = text.find(quote, cursor)
        if found < 0:
            break
        starts.append(found)
        cursor = found + 1
    require(bool(starts), 'Nonexact or missing source quote')
    occurrence = evidence['occurrence']
    if occurrence is None:
        require(len(starts) == 1, 'Ambiguous quote requires occurrence')
        occurrence = 0
    require(type(occurrence) is int and 0 <= occurrence < len(starts),
            'Invalid quote occurrence')
    start = starts[occurrence]
    return {'quote': quote, 'start': start, 'end': start + len(quote)}


def _resolve_tree(value, text):
    if isinstance(value, dict):
        if set(value) == {'quote', 'occurrence'}:
            return resolve_quote(text, value)
        return {key: _resolve_tree(item, text) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve_tree(item, text) for item in value]
    return value


def inside(inner, outer):
    return outer['start'] <= inner['start'] < inner['end'] <= outer['end']


def validate_and_compile(envelope, response):
    text = envelope['review_text']
    require(envelope['review_sha256'] == sha(text), 'Input text hash mismatch')
    schema = json.loads(SCHEMA_PATH.read_text())
    Draft202012Validator.check_schema(schema)
    errors = sorted(Draft202012Validator(schema).iter_errors(response), key=lambda e: str(e.path))
    require(not errors, 'Schema: ' + '; '.join(error.message for error in errors[:5]))
    require(response['review_id'] == envelope['review_id'], 'Review ID mismatch')
    require(response['review_sha256'] == envelope['review_sha256'], 'Response text hash mismatch')
    require(bool(response['statements']) == (response['abstention_reason'] is None),
            'Abstention reason must exist only for an empty statement list')
    record = _resolve_tree(copy.deepcopy(response), text)
    ids = set()
    for statement in record['statements']:
        require(statement['id'] not in ids, 'Duplicate statement ID')
        ids.add(statement['id'])
        passage = statement['passage']
        refs = {ref['id']: ref for ref in statement['referents']}
        claims = {claim['id']: claim for claim in statement['claims']}
        require(len(refs) == len(statement['referents']), 'Duplicate referent ID')
        require(len(claims) == len(statement['claims']), 'Duplicate claim ID')
        for ref in refs.values():
            name = ref['name_evidence']
            require(ref['relation_to_anchor'] != 'explicit_other_setting' or name is not None,
                    'Explicit other setting needs a source name quote')
            if name is not None:
                require(inside(name, passage), 'Referent evidence outside passage')
        for claim in claims.values():
            require(claim['referent_id'] in refs, 'Dangling claim referent')
            require(inside(claim['evidence'], passage), 'Claim evidence outside passage')
            if claim['experiencer_evidence'] is not None:
                require(claim['kind'] == 'personal_emotion', 'Experiencer only belongs to personal emotion')
                require(inside(claim['experiencer_evidence'], passage), 'Experiencer outside passage')
        for link in statement['relations']:
            require(link['from_claim'] in claims and link['to_claim'] in claims,
                    'Dangling relation endpoint')
            require(link['from_claim'] != link['to_claim'], 'Self relation')
            require(inside(link['evidence'], passage), 'Relation evidence outside passage')
            for endpoint in (link['from_claim'], link['to_claim']):
                require(inside(claims[endpoint]['evidence'], link['evidence']),
                        'Relation quote does not cover both endpoint claims')
    record['validation'] = 'mechanical_only_semantics_unmeasured'
    return record


def candidate_texts(record):
    """Same passage selection for both candidate branches; no final membership."""
    passages = {}
    linked = []
    routing = []
    held = []
    for statement in record['statements']:
        refs = {ref['id']: ref for ref in statement['referents']}
        targets = {ref['relation_to_anchor'] for ref in refs.values()}
        if statement['scope'] != 'place_environment' or 'source_setting' not in targets or 'unresolved' in targets:
            held.append(statement['id'])
            continue
        passage = statement['passage']
        passages[passage['start'], passage['end']] = passage
        # Normalize local IDs so arbitrary extractor numbering is not an input cue.
        ref_names = {ref['id']: f'r{i}' for i, ref in enumerate(statement['referents'])}
        claim_names = {claim['id']: f'c{i}' for i, claim in enumerate(statement['claims'])}
        frame = {
            'passage': passage['quote'],
            'referents': [dict(id=ref_names[ref['id']], target=ref['relation_to_anchor'],
                               setting=ref['setting_kind'],
                               **({'name': ref['name_evidence']['quote']} if ref['name_evidence'] else {}))
                          for ref in statement['referents']],
            'claims': [], 'relations': [],
        }
        for claim in statement['claims']:
            item = {'id': claim_names[claim['id']], 'target': ref_names[claim['referent_id']],
                    'kind': claim['kind'], 'text': claim['evidence']['quote']}
            if claim['experiencer_evidence']:
                item['experiencer'] = claim['experiencer_evidence']['quote']
            frame['claims'].append(item)
            if refs[claim['referent_id']]['relation_to_anchor'] == 'source_setting':
                routing.append({'statement_id': statement['id'], 'claim_id': claim['id'],
                                'descriptor_tags': claim['descriptor_tags']})
        for link in statement['relations']:
            frame['relations'].append({'from': claim_names[link['from_claim']],
                                       'to': claim_names[link['to_claim']],
                                       'type': link['type'], 'evidence': link['evidence']['quote']})
        # Review/candidate IDs and descriptor metadata are deliberately absent here.
        linked.append(json.dumps(frame, ensure_ascii=False, sort_keys=True, separators=(',', ':')))
    selected = [passages[key] for key in sorted(passages)]
    return {
        'review_id': record['review_id'],
        'original_passages': selected,
        'linked_statement_texts': linked,
        'source_descriptor_membership': routing,
        'held_statement_ids': held,
        'original_block_available': bool(selected),
        'linked_block_available': bool(linked),
        'training_admitted': False,
        'status': 'candidate_serialization_not_embeddings_or_verified_location_membership',
    }


def prepare(sample_path, candidates_path, output):
    sample = json.loads(sample_path.read_text())
    with candidates_path.open(newline='') as handle:
        candidates = {row['site_name']: row for row in csv.DictReader(handle)}
    envelopes = []
    seen = set()
    for source_name, rows in sample.items():
        require(len(rows) <= 30, 'Per-candidate cap exceeded')
        for row in rows:
            require(row['place_name'] == source_name, 'Source place mismatch')
            digest = sha(source_name + '\0' + row['text'])
            require(digest == row['source_record_hash'] and digest not in seen, 'Invalid/duplicate review hash')
            require(row['PUBLIC_NAME'] in candidates, 'Unresolved candidate-name link')
            require(0 < len(row['text']) <= 50000, 'Empty/over-cap review: never silently truncate')
            seen.add(digest)
            envelopes.append({
                'codebook_version': VERSION, 'review_id': digest,
                'review_sha256': sha(row['text']), 'review_text': row['text'],
                'source_anchor': {'source_name': source_name, 'published_name': row['PUBLIC_NAME'],
                                  'candidate_site_id': candidates[row['PUBLIC_NAME']]['ppr_site_id']},
                'date': {'kind': 'relative_unresolved', 'reported_value': row['time'], 'reference_time': None},
                'gate_v04_status': 'not_run_for_this_batch',
                'location_membership_status': 'candidate_only',
            })
    require(len(envelopes) <= 600, 'Batch cap exceeded')
    envelopes.sort(key=lambda row: row['review_id'])
    output.mkdir(parents=True, exist_ok=True)
    payload = ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n' for row in envelopes)
    (output / 'extraction_requests.jsonl').write_text(payload)
    manifest = {
        'codebook_version': VERSION, 'review_count': len(envelopes),
        'candidate_count': len({row['source_anchor']['candidate_site_id'] for row in envelopes}),
        'schema_sha256': sha(SCHEMA_PATH.read_text()), 'prompt_sha256': sha(PROMPT_PATH.read_text()),
        'request_file_sha256': sha(payload), 'source_sample_sha256': sha(sample_path.read_text()),
        'character_length_range': [min(len(row['review_text']) for row in envelopes),
                                   max(len(row['review_text']) for row in envelopes)],
        'review_identity_feature': False, 'star_ratings_or_pp_targets_in_requests': False,
        'calls_executed': 0, 'embeddings_computed': 0, 'training_admitted': 0,
        'token_lengths': 'not_measured; tokenizer/context budget must be checked before inference',
        'scope': 'User-authorized local pilot request preparation, not an executed extraction batch',
    }
    (output / 'request_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    prep = sub.add_parser('prepare')
    prep.add_argument('--sample', type=Path, required=True)
    prep.add_argument('--candidates', type=Path, required=True)
    prep.add_argument('--output', type=Path, required=True)
    check = sub.add_parser('validate')
    check.add_argument('--request', type=Path, required=True)
    check.add_argument('--response', type=Path, required=True)
    check.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'prepare':
        print(json.dumps(prepare(args.sample, args.candidates, args.output), indent=2))
    else:
        request = json.loads(args.request.read_text())
        response = json.loads(args.response.read_text())
        record = validate_and_compile(request, response)
        candidate = candidate_texts(record)
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / 'validated_statements.json').write_text(json.dumps(record, indent=2) + '\n')
        (args.output / 'candidate_texts.json').write_text(json.dumps(candidate, indent=2) + '\n')
        print(json.dumps({'review_id': record['review_id'], 'statements': len(record['statements']),
                          'candidate_original_passages': len(candidate['original_passages']),
                          'candidate_linked_texts': len(candidate['linked_statement_texts']),
                          'validation': record['validation']}, indent=2))


if __name__ == '__main__':
    main()
