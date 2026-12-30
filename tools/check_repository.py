"""Check current navigation and byte-for-byte preservation without ML dependencies."""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def headings(text):
    slugs = set()
    occurrences = {}
    for line in text.splitlines():
        match = re.match(r'^#{1,6}\s+(.+?)\s*#*$', line)
        if not match:
            continue
        title = re.sub(r'<[^>]+>', '', match.group(1)).lower().replace('`', '')
        title = ''.join(c for c in title if c in '-_ ' or unicodedata.category(c)[0] in 'LN')
        slug = title.replace(' ', '-')
        count = occurrences.get(slug, 0)
        occurrences[slug] = count + 1
        slugs.add(slug if count == 0 else f'{slug}-{count}')
    return slugs


def check():
    failures = []
    manifest = json.loads((ROOT / 'archive/manifest.json').read_text())
    originals = manifest['original_files']
    if len(originals) != manifest['original_file_count']:
        failures.append('Preservation manifest file count is inconsistent')
    if len({x['original_path'] for x in originals}) != len(originals):
        failures.append('Preservation manifest has duplicate original paths')
    for record in originals:
        path = ROOT / record['archived_path']
        if not path.is_file():
            failures.append('Missing original: ' + record['original_path'])
        elif path.stat().st_size != record['bytes'] or digest(path) != record['sha256']:
            failures.append('Changed original: ' + record['original_path'])
    for record in manifest['unchanged_promoted_copies']:
        path = ROOT / record['current_path']
        source = ROOT / manifest['archive_root'] / record['source_original_path']
        if not path.is_file() or digest(path) != record['sha256'] or digest(path) != digest(source):
            failures.append('Changed promoted copy: ' + record['current_path'])

    migration = json.loads((ROOT / 'project_plan/REORGANIZATION_2026-12-30.json').read_text())
    snapshot = json.loads((ROOT / 'archive/pre_phase_reorganization_2026-12-30/manifest.json').read_text())
    for record in snapshot['files']:
        path = ROOT / record['archived_path']
        if not path.is_file() or digest(path) != record['sha256']:
            failures.append('Changed reorganization snapshot: ' + record['original_path'])
    for record in migration['moved_files']:
        path = ROOT / record['new_path']
        if not path.is_file():
            failures.append('Missing migrated file: ' + record['new_path'])
        elif not path.suffix == '.md' and digest(path) != record['original_sha256']:
            failures.append('Changed migrated artifact: ' + record['new_path'])
    for number in range(1, 13):
        if len(list((ROOT / 'project_plan').glob(f'P{number}_*/README.md'))) != 1:
            failures.append(f'Missing or ambiguous P{number} entry')
    pilot_release = json.loads((ROOT / 'project_plan/pilot_protocol_release_v1.json').read_text())
    for relative, expected in pilot_release['file_sha256'].items():
        path = ROOT / relative
        if not path.is_file() or digest(path) != expected:
            failures.append('Changed frozen pilot protocol/configuration/membership: ' + relative)
    if pilot_release['completed_pilot_phases'] != ['P1', 'P2', 'P3']:
        failures.append('Pilot closure phase register changed')
    if pilot_release['full_dataset_released'] or pilot_release['source_rights_newly_established'] or pilot_release['independent_accuracy_claimed']:
        failures.append('Protocol freeze cannot promote dataset, source rights or independent accuracy')

    documents = [ROOT / 'README.md', ROOT / 'AGENTS.md', ROOT / 'archive/README.md']
    documents.extend((ROOT / 'archive/superseded').rglob('*.md'))
    documents.append(ROOT / 'archive/pre_phase_reorganization_2026-12-30/README.md')
    for directory in ('docs', 'evidence', 'tools', 'project_plan', 'references', '12-19 execution plan'):
        documents.extend((ROOT / directory).rglob('*.md'))
    link_count = 0
    for document in documents:
        text = document.read_text(encoding='utf-8')
        # Only current navigation is editable; historical links remain frozen.
        text = re.sub(r'```.*?```', '', text, flags=re.S)
        for match in re.finditer(r'!?\[[^\]]*\]\((<[^>]+>|[^)]+)\)', text):
            raw = match.group(1).strip().strip('<>')
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc:
                continue
            link_count += 1
            target = (document.parent / unquote(parsed.path)).resolve() if parsed.path else document
            if not target.is_relative_to(ROOT):
                failures.append(f'Link escapes repository: {document.relative_to(ROOT)} → {raw}')
                continue
            if not target.exists():
                failures.append(f'Broken link: {document.relative_to(ROOT)} → {raw}')
            elif parsed.fragment and target.suffix == '.md' and 'pre_milestone_2026-11-30' not in target.parts and 'pre_phase_reorganization_2026-12-30' not in target.parts:
                if unquote(parsed.fragment) not in headings(target.read_text()):
                    failures.append(f'Broken anchor: {document.relative_to(ROOT)} → {raw}')

    source_count = 0
    for source in (ROOT / 'tools').rglob('*.py'):
        source_count += 1
        try:
            ast.parse(source.read_text(), filename=str(source))
        except SyntaxError as error:
            failures.append(str(error))
    summary = {'original_files_preserved': len(originals),
               'unchanged_promoted_copies': len(manifest['unchanged_promoted_copies']),
               'reorganization_snapshots_preserved': len(snapshot['files']),
               'migrated_files_checked': len(migration['moved_files']),
               'frozen_pilot_contract_files_verified': len(pilot_release['file_sha256']),
               'current_documents': len(documents), 'local_links_checked': link_count,
               'current_python_files_parsed': source_count, 'failures': failures}
    print(json.dumps(summary, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(check())

