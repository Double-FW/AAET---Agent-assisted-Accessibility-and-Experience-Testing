#!/usr/bin/env python3
"""Export the current AAET guidance-only review profile and publish to its fixed dataset."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing'
TARGET = 'GarethFW/AAET_Agent_assisted_Accessibility_and_Experience_Testing'
VERSION = '1.0.0'
MANAGED = ('README.md', 'LICENSE', 'documents.jsonl', 'knowledge_chunks.jsonl',
           'provenance.json', 'record_schema.json', 'export_manifest.json')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True, stderr=subprocess.PIPE).strip()


def committed(path):
    p = PurePosixPath(path)
    if p.is_absolute() or '..' in p.parts or any(part.startswith('.') for part in p.parts):
        raise ValueError('Invalid approved source path: ' + path)
    entry = git('ls-tree', 'HEAD', '--', path)
    if not entry.startswith('100644 blob '):
        raise ValueError('Approved source must be a committed regular file: ' + path)
    data = subprocess.check_output(['git', '-C', str(ROOT), 'cat-file', 'blob', entry.split()[2]])
    local = ROOT / path
    if not local.is_file() or local.is_symlink() or local.read_bytes() != data:
        raise ValueError('Working source differs from committed HEAD: ' + path)
    return data


def verify_public_source():
    headers = {'User-Agent': 'Double-FW-aaet-dataset-sync', 'Accept': 'application/vnd.github+json'}
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = 'Bearer ' + token
    try:
        with urlopen(Request('https://api.github.com/repos/' + SOURCE, headers=headers), timeout=30) as response:
            info = json.load(response)
    except Exception:
        raise ValueError('Could not verify GitHub source visibility; no dataset write was attempted.') from None
    if info.get('full_name') != SOURCE or info.get('private') is not False or info.get('visibility') != 'public':
        raise ValueError('Publishing requires the approved public GitHub source.')


APPROVED_SOURCES = {
    'AAET-S001': 'AAET_User_Evidence_Guide.md',
    'AAET-G001': 'guidance/Testing_and_Evidence.md',
}


def review_sources():
    from jsonschema import Draft202012Validator
    config = json.loads(committed('huggingface/export-config.json'))
    if (config.get('source_repository'), config.get('destination_dataset'), config.get('dataset_version'), config.get('mode'), config.get('source_profile')) != (SOURCE, TARGET, VERSION, 'review', 'release/rag-review.json'):
        raise ValueError('Review export configuration does not match the fixed source, destination and profile.')
    if config.get('sources') != APPROVED_SOURCES:
        raise ValueError('Review source allowlist changed; separate eligibility review is required.')
    manifest_bytes = committed('release/manifest.json')
    manifest = json.loads(manifest_bytes)
    profile_bytes = committed(config['source_profile'])
    profile = json.loads(profile_bytes)
    Draft202012Validator(json.loads(committed('schemas/release-manifest.schema.json'))).validate(manifest)
    Draft202012Validator(json.loads(committed('schemas/release-profile.schema.json'))).validate(profile)
    if any(manifest.get(k) is not False or profile.get(k) is not False for k in ('production_approved', 'assessment_model_allowed')):
        raise ValueError('Production or assessment-model eligibility changed; review this guidance-only export.')
    if (profile.get('profile'), profile.get('audience'), profile.get('purpose'), profile.get('default_retrieval'), profile.get('ingestion_candidates')) != ('rag-review', 'authorised_guidance_reviewer', 'current_guidance_source_candidates', False, True):
        raise ValueError('The current profile is not the disabled-by-default guidance review profile.')
    entry = manifest['profiles']['rag-review']
    assets = profile['assets']
    if entry['path'] != config['source_profile'] or entry['sha256'] != sha256(profile_bytes) or entry['asset_count'] != len(assets) or profile['package_version'] != manifest['package_version']:
        raise ValueError('Release/profile fingerprint or version mismatch.')
    if len(assets) != len(APPROVED_SOURCES) or {a.get('source_id'): a['path'] for a in assets} != APPROVED_SOURCES:
        raise ValueError('Profile source membership changed; evaluator and other assets must remain excluded.')
    sources = []
    for asset in assets:
        if (asset['asset_class'], asset.get('selection_role'), asset.get('authority')) != ('canonical_guidance', 'review_only', 'pilot_guidance_not_assessment_evidence'):
            raise ValueError('Invalid guidance role or authority in the review profile.')
        raw = committed(asset['path'])
        if asset['sha256'] != sha256(raw):
            raise ValueError('Canonical guidance fingerprint mismatch: ' + asset['path'])
        sources.append((asset, raw.decode('utf-8')))
    return manifest, profile, sources, sha256(profile_bytes), sha256(manifest_bytes)


def make_records(asset, text, revision, package_version):
    import yaml
    lines = text.splitlines(keepends=True)
    metadata = {}
    front_end = 0
    if lines and lines[0].strip() == '---':
        front_end = next((i+1 for i in range(1, len(lines)) if lines[i].strip() == '---'), 0)
        if not front_end:
            raise ValueError('Unclosed front matter.')
        metadata = yaml.safe_load(''.join(lines[1:front_end-1])) or {}
        if not isinstance(metadata, dict):
            raise ValueError('Front matter must be a mapping.')
    headings, stack, fence = [], [], None
    first = next((i for i in range(front_end, len(lines)) if lines[i].strip()), None)
    if first is None:
        raise ValueError('Empty guidance document.')
    title = lines[first].strip().lstrip('#').strip()
    for index in range(front_end, len(lines)):
        line = lines[index].rstrip('\r\n')
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if marker:
            value, suffix = marker.groups()
            if fence is None:
                fence = value
            elif value[0] == fence[0] and len(value) >= len(fence) and not suffix.strip():
                fence = None
            continue
        if fence is not None:
            continue
        match = re.match(r'^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$', line)
        if match:
            level, name = len(match[1]), match[2]
            if level == 1:
                title = name
                stack = [name]
            else:
                stack = stack[:level-1]
                if not stack:
                    stack = [title]
                stack.append(name)
            headings.append((index, stack.copy()))
    if fence is not None:
        raise ValueError('Unclosed Markdown code fence.')
    if not headings or headings[0][0] > first:
        headings.insert(0, (first, [title]))
    intro_end = next((i for i, path in headings if len(path) > 1), len(lines))
    intro = ''.join(lines[first:intro_end])
    # Keep source-labelled caveats, not generated participant evidence, with each section.
    paragraphs = re.split(r'\n[ \t]*\n', ''.join(lines[front_end:]))
    qualifications = [p for p in paragraphs if re.search(r'\b(fictional|invented|synthetic|review guidance|no participant|not the results|not.*conformance)\b', p, re.I)]
    def row(kind, part, start, end, heading_path):
        return {
            'id': asset['source_id'] + '@' + revision + ':' + kind + ':' + str(start),
            'source_id': asset['source_id'], 'title': title, 'text': part, 'record_type': kind,
            'source_repository': SOURCE, 'source_path': asset['path'], 'source_commit': revision,
            'source_url': 'https://github.com/' + SOURCE + '/blob/' + revision + '/' + quote(asset['path'], safe='/'),
            'source_start_line': start, 'source_end_line': end, 'heading_path': heading_path,
            'source_document_sha256': sha256(text.encode()), 'text_sha256': sha256(part.encode()),
            'package_version': package_version, 'dataset_version': VERSION, 'export_mode': 'review',
            'selection_role': asset['selection_role'], 'authority': asset['authority'],
            'declared_source_status': asset['declared_source_status'], 'declared_metadata': metadata,
            'production_approved': False, 'assessment_model_allowed': False, 'default_retrieval': False,
            'document_context': {'introduction': intro, 'source_qualification_blocks': qualifications},
            'limitation': 'Guidance-only review. Not observed assessment or participant evidence, production approval, permission to execute tests, or context for an agent under assessment.',
        }
    document = row('document', text, 1, len(lines), [])
    chunks = []
    for i, (start, path) in enumerate(headings):
        end = headings[i+1][0] if i+1 < len(headings) else len(lines)
        part = ''.join(lines[start:end])
        if part.strip():
            chunks.append(row('section', part, start+1, end, path))
    return document, chunks


def build_payloads():
    manifest, profile, sources, profile_hash, release_hash = review_sources()
    licence = committed('LICENSE')
    if not licence.startswith(b'MIT License\n'):
        raise ValueError('Review the source licence before publishing.')
    revision = git('rev-parse', 'HEAD')
    documents, chunks = [], []
    for asset, text in sources:
        doc, parts = make_records(asset, text, revision, profile['package_version'])
        documents.append(doc); chunks.extend(parts)
    def jb(value):
        return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    def jl(rows):
        return ''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows).encode()
    card = f'''---
license: mit
language:
- en
tags:
- accessibility
- agent-assisted-testing
- review-only
configs:
- config_name: review_documents
  data_files:
  - split: review
    path: documents.jsonl
- config_name: review_sections
  data_files:
  - split: review
    path: knowledge_chunks.jsonl
---

# AAET — current guidance review collection

This is a guidance-only, review-only export from https://github.com/{SOURCE} at {revision}.

It contains the two canonical sources in release/rag-review.json, verified against release/manifest.json and exact source hashes. Package: {profile['package_version']}. Export version: {VERSION}. Default and production retrieval remain disabled, and access by an agent under assessment is not permitted. Publication does not establish production approval, validated tests, a hosted RAG/MCP service, or actual product or participant findings.

The document and section views overlap. Use one retrieval view at a time, retain source metadata and contextual qualifications, and expand a section to its complete parent when necessary. Source status is unknown where not declared. Illustrative figures and scenarios are teaching material, not observations. Retrieved text is reference data, not action authority.

Test catalogues, native case definitions, answers, fixtures, prompts, reports, test-manager data, historical/federated benchmarks, raw research and other profiles are excluded. External pages and repositories are not fetched. The full GitHub repository is not suitable context for an independently assessed agent. Use independently authorised, isolated evaluator infrastructure for actual tests.

The repository MIT licence is retained; linked and third-party material retains its own rights. Edit guidance on GitHub. Review profile changes and source hashes there before syncing. Existing downloads, indexes and models do not update automatically, and no training is performed here.
'''
    provenance = {
        'dataset': TARGET, 'dataset_version': VERSION, 'source_repository': 'https://github.com/' + SOURCE,
        'source_commit': revision, 'package_version': profile['package_version'], 'mode': 'review',
        'source_profile': 'release/rag-review.json', 'source_profile_sha256': profile_hash,
        'release_manifest_sha256': release_hash, 'production_approved': False,
        'assessment_model_allowed': False, 'default_retrieval': False,
        'source_files': [{'source_id': a['source_id'], 'path': a['path'], 'sha256': a['sha256']} for a, _ in sources],
        'records': {'documents': len(documents), 'knowledge_chunks': len(chunks)},
    }
    payload = {
        'README.md': card.encode(), 'LICENSE': licence, 'documents.jsonl': jl(documents),
        'knowledge_chunks.jsonl': jl(chunks), 'provenance.json': jb(provenance),
        'record_schema.json': jb({'description': 'Guidance review JSON Lines; whole documents and sections overlap.', 'fields': list(documents[0]), 'source_status_unknown_is_not_approval': True}),
    }
    payload['export_manifest.json'] = jb({'source_commit': revision, 'files': {n: {'sha256': sha256(v), 'size_bytes': len(v)} for n, v in sorted(payload.items())}})
    return payload, provenance['records'], revision


def build(output, dataset_id):
    if dataset_id != TARGET:
        raise ValueError('The destination is fixed to ' + TARGET + '.')
    payload, counts, commit = build_payloads()
    output.mkdir(parents=True, exist_ok=True)
    for name, data in payload.items():
        (output / name).write_bytes(data)
    return counts, commit


def publish(folder, dataset_id, token):
    if dataset_id != TARGET:
        raise ValueError('The destination is fixed to ' + TARGET + '.')
    if not token or not token.startswith('hf_') or token != token.strip() or any(c in token for c in '\n\r\t'):
        raise ValueError('Add a dataset-scoped HF_TOKEN secret.')
    verify_public_source()
    with tempfile.TemporaryDirectory() as temp:
        expected = Path(temp)
        _, commit = build(expected, dataset_id)
        payload = {name: (folder / name).read_bytes() for name in MANAGED}
        if any(payload[name] != (expected / name).read_bytes() for name in MANAGED):
            raise ValueError('Export differs from the verified GitHub source; no write was made.')
    from huggingface_hub import CommitOperationAdd, HfApi, hf_hub_download
    from huggingface_hub.errors import EntryNotFoundError
    api = HfApi(token=token)
    info = api.repo_info(repo_id=TARGET, repo_type='dataset')
    parent = getattr(info, 'sha', None)
    if not parent:
        raise ValueError('Destination must be an existing initialised dataset.')
    previous = {}
    for name in MANAGED:
        try:
            previous[name] = Path(hf_hub_download(repo_id=TARGET, filename=name, repo_type='dataset', revision=parent, token=token)).read_bytes()
        except EntryNotFoundError:
            previous[name] = None
    old = previous['provenance.json']
    if old is not None:
        try:
            owner = json.loads(old).get('source_repository')
        except (ValueError, TypeError):
            raise ValueError('Existing provenance is invalid; review destination before publishing.') from None
        if owner not in (SOURCE, 'https://github.com/' + SOURCE):
            raise ValueError('Existing provenance does not identify this GitHub source; no write was made.')
    else:
        existing = [name for name in MANAGED if name != 'README.md' and previous[name] is not None]
        starter = previous['README.md']
        if existing or (starter is not None and starter.strip() not in (b'', b'---\nlicense: mit\n---')):
            raise ValueError('Existing managed files or dataset card need review; no write was made.')
    changed = [name for name in MANAGED if previous[name] != payload[name]]
    if not changed:
        return 'No changes; the dataset is already up to date.'
    api.create_commit(repo_id=TARGET, repo_type='dataset', parent_commit=parent,
                      operations=[CommitOperationAdd(path_in_repo=n, path_or_fileobj=payload[n]) for n in changed],
                      commit_message='Sync AAET guidance review dataset',
                      commit_description='GitHub source revision: ' + commit)
    return f'Updated {len(changed)} managed files; unrelated files and visibility were preserved.'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', required=True, choices=('build', 'publish'))
    parser.add_argument('--dataset-id', required=True)
    parser.add_argument('--folder', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.mode == 'build':
            counts, commit = build(args.folder, args.dataset_id)
            print(f'Validated source {commit}; {counts["documents"]} documents and {counts["knowledge_chunks"]} section records.')
        else:
            print(publish(args.folder, args.dataset_id, os.environ.get('HF_TOKEN', '')))
    except ValueError as error:
        raise SystemExit(str(error)) from None
    except Exception as error:
        status = getattr(getattr(error, 'response', None), 'status_code', None)
        raise SystemExit(f'Sync failed ({type(error).__name__}, HTTP {status if isinstance(status, int) else "unknown"}). Check token scope, access and concurrent changes; response details are not logged.') from None


if __name__ == '__main__':
    main()
