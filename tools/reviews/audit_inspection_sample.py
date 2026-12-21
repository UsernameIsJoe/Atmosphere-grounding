#!/usr/bin/env python3
"""Audit a bounded research-table inspection; never emits review text or ML inputs.

Input JSON maps source place names to at most 30 source records each. This is a
mechanical receipt only. A matching published PUBLIC_NAME is a candidate link,
not verified Google identity, scene correspondence, or permission to train.
"""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sample', type=Path, required=True)
    parser.add_argument('--candidates', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sample = json.loads(args.sample.read_text())
    with args.candidates.open(newline='') as handle:
        candidates = list(csv.DictReader(handle))
    by_name = {row['site_name']: row for row in candidates}
    assert len(by_name) == len(candidates), 'Ambiguous candidate names'
    inventory = []
    seen = set()
    for source_name, records in sample.items():
        assert len(records) <= 30, 'Per-candidate review inspection cap'
        for row in records:
            assert row['place_name'] == source_name
            assert isinstance(row['text'], str) and row['text'].strip()
            digest = hashlib.sha256((source_name + '\0' + row['text']).encode()).hexdigest()
            assert digest == row['source_record_hash'], 'Record hash mismatch'
            assert digest not in seen, 'Duplicate source record'
            seen.add(digest)
            candidate = by_name.get(row['PUBLIC_NAME'])
            assert candidate is not None, 'Unresolved published-name candidate link'
            date = row['time'].strip()
            date_kind = ('relative_only' if re.fullmatch(r'(?:a|an|\d+)\s+(?:year|month|week|day|hour|minute)s? ago', date)
                         else 'absolute_looking_unverified' if re.match(r'\d{4}-\d\d-\d\d', date)
                         else 'unresolved')
            inventory.append({
                'source_record_hash': digest,
                'ppr_site_id': candidate['ppr_site_id'],
                'published_name_exact_candidate_link': True,
                'date_kind': date_kind,
                'text_characters': len(row['text']),
                'text_sha256': hashlib.sha256(row['text'].encode()).hexdigest(),
                'scene_membership': 'unresolved',
                'permission_state': 'inspection_only_reuse_unresolved',
                'admitted_to_training': False,
            })
    assert len(inventory) <= 600, 'Overall inspection cap'
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / 'review_inspection_inventory.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(inventory[0]))
        writer.writeheader()
        writer.writerows(inventory)
    receipt = {
        'sample_file_sha256': hashlib.sha256(args.sample.read_bytes()).hexdigest(),
        'selected_reviews': len(inventory),
        'unique_source_record_hashes': len(seen),
        'candidate_sites': len({row['ppr_site_id'] for row in inventory}),
        'exact_published_name_candidate_links': sum(row['published_name_exact_candidate_link'] for row in inventory),
        'relative_date_only_records': sum(row['date_kind'] == 'relative_only' for row in inventory),
        'admitted_to_training': 0,
        'scope': 'Mechanical integrity and candidate-name association only; no semantic labels, eligibility accuracy or source-use clearance',
    }
    (args.output / 'mechanical_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
