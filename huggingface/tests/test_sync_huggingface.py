import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType, SimpleNamespace
import sys
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('lifecycle_sync', Path(__file__).parents[2] / 'scripts' / 'sync_huggingface.py')
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class SyncChecks(unittest.TestCase):





    def test_dataset_rejects_wrong_target(self):
        with TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, 'fixed'):
                sync.build(Path(temp), 'GarethFW/wrong')


    def test_fixed_destination_rejects_before_network(self):
        with patch.object(sync, 'verify_public_source') as verify:
            with self.assertRaisesRegex(ValueError, 'fixed'):
                sync.publish(Path('.'), 'GarethFW/other', 'hf_example')
            with self.assertRaisesRegex(ValueError, 'HF_TOKEN'):
                sync.publish(Path('.'), sync.TARGET, '')
            verify.assert_not_called()

    def test_unknown_managed_files_are_never_overwritten_and_noop(self):
        class Missing(Exception):
            pass
        hub = ModuleType('huggingface_hub')
        errors = ModuleType('huggingface_hub.errors')
        errors.EntryNotFoundError = Missing
        api = Mock()
        api.repo_info.return_value = SimpleNamespace(sha='previous-head')
        hub.HfApi = Mock(return_value=api)
        hub.CommitOperationAdd = SimpleNamespace
        with TemporaryDirectory() as temp:
            folder = Path(temp) / 'export'; folder.mkdir()
            for n in sync.MANAGED:
                (folder / n).write_text(json.dumps({'source_repository': sync.SOURCE}) if n == 'provenance.json' else n)
            def fake_build(out, target):
                for name in sync.MANAGED:
                    (out / name).write_bytes((folder / name).read_bytes())
                return {}, 'source-sha'
            unknown = Path(temp) / 'unknown'; unknown.write_text('Existing dataset card')
            def unsafe_download(**kwargs):
                if kwargs['filename'] == 'README.md':
                    return unknown
                raise Missing()
            hub.hf_hub_download = unsafe_download
            with patch.dict(sys.modules, {'huggingface_hub': hub, 'huggingface_hub.errors': errors}), patch.object(sync, 'verify_public_source'), patch.object(sync, 'build', fake_build):
                with self.assertRaisesRegex(ValueError, 'need review'):
                    sync.publish(folder, sync.TARGET, 'hf_example')
                api.create_commit.assert_not_called()
                starter = Path(temp) / 'starter'; starter.write_text('---\nlicense: mit\n---\n')
                def starter_download(**kwargs):
                    if kwargs['filename'] == 'README.md':
                        return starter
                    raise Missing()
                hub.hf_hub_download = starter_download
                self.assertIn('Updated 7 managed files', sync.publish(folder, sync.TARGET, 'hf_example'))
                call = api.create_commit.call_args.kwargs
                self.assertEqual(call['parent_commit'], 'previous-head')
                self.assertEqual({op.path_in_repo for op in call['operations']}, set(sync.MANAGED))
                api.create_commit.reset_mock()
                hub.hf_hub_download = lambda **kwargs: folder / kwargs['filename']
                self.assertIn('already up to date', sync.publish(folder, sync.TARGET, 'hf_example'))
                api.create_commit.assert_not_called()
                (folder / 'provenance.json').write_text(json.dumps({'source_repository': 'other/repo'}))
                with self.assertRaisesRegex(ValueError, 'does not identify'):
                    sync.publish(folder, sync.TARGET, 'hf_example')
                api.create_commit.assert_not_called()



class GuidanceBoundaryChecks(unittest.TestCase):
    def edited_read(self, mutator):
        original = sync.committed
        def read(path):
            raw = original(path)
            return mutator(path, raw)
        return read

    def test_complete_sources_exact_spans_and_review_flags(self):
        payload, counts, revision = sync.build_payloads()
        docs = [json.loads(line) for line in payload['documents.jsonl'].splitlines()]
        sections = [json.loads(line) for line in payload['knowledge_chunks.jsonl'].splitlines()]
        self.assertEqual(counts['documents'], 2)
        self.assertEqual({d['source_id']: d['source_path'] for d in docs}, sync.APPROVED_SOURCES)
        self.assertEqual(set(payload), set(sync.MANAGED))
        allrows = docs + sections
        self.assertEqual(len({r['id'] for r in allrows}), len(allrows))
        source = {d['source_path']: d['text'] for d in docs}
        for row in allrows:
            self.assertIn(row['source_path'], sync.APPROVED_SOURCES.values())
            self.assertIs(row['production_approved'], False)
            self.assertIs(row['assessment_model_allowed'], False)
            self.assertIs(row['default_retrieval'], False)
            self.assertEqual(row['source_commit'], revision)
            self.assertEqual(row['authority'], 'pilot_guidance_not_assessment_evidence')
            self.assertEqual(row['text_sha256'], sync.sha256(row['text'].encode()))
            raw = sync.committed(row['source_path']).decode()
            self.assertEqual(source[row['source_path']], raw)
            if row['record_type'] == 'section':
                self.assertEqual(row['text'], ''.join(raw.splitlines(keepends=True)[row['source_start_line']-1:row['source_end_line']]))
            self.assertTrue(row['document_context']['introduction'])
        unknown = next(r for r in docs if r['source_id'] == 'AAET-S001')
        self.assertEqual(unknown['declared_source_status'], 'unknown')
        self.assertTrue(any('invented' in p.lower() for p in unknown['document_context']['source_qualification_blocks']))

    def test_evaluator_definition_cannot_join_source_profile(self):
        def mutate(path, raw):
            if path == 'release/rag-review.json':
                obj = json.loads(raw)
                extra = dict(obj['assets'][0], path='contract.json', source_id='AAET-S004')
                obj['assets'].append(extra)
                return json.dumps(obj).encode()
            if path == 'release/manifest.json':
                obj = json.loads(raw)
                modified = mutate('release/rag-review.json', sync.committed('release/rag-review.json'))
                obj['profiles']['rag-review']['sha256'] = sync.sha256(modified)
                obj['profiles']['rag-review']['asset_count'] = 3
                return json.dumps(obj).encode()
            return raw
        # Capture the original reader to avoid recursively calling the patched reader.
        original = sync.committed
        def read(path):
            raw = original(path)
            if path == 'release/manifest.json':
                obj = json.loads(raw)
                modified = mutate('release/rag-review.json', original('release/rag-review.json'))
                obj['profiles']['rag-review'].update(sha256=sync.sha256(modified), asset_count=3)
                return json.dumps(obj).encode()
            return mutate(path, raw)
        with patch.object(sync, 'committed', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'membership changed'):
                sync.review_sources()

    def test_profile_fingerprint_mismatch_is_rejected(self):
        def mutate(path, raw):
            if path == 'release/manifest.json':
                value = json.loads(raw); value['profiles']['rag-review']['sha256'] = '0'*64
                return json.dumps(value).encode()
            return raw
        with patch.object(sync, 'committed', side_effect=self.edited_read(mutate)):
            with self.assertRaisesRegex(ValueError, 'fingerprint'):
                sync.review_sources()

    def test_source_fingerprint_mismatch_is_rejected(self):
        def mutate(path, raw):
            return raw + b'\nUnreviewed change.\n' if path == 'AAET_User_Evidence_Guide.md' else raw
        with patch.object(sync, 'committed', side_effect=self.edited_read(mutate)):
            with self.assertRaisesRegex(ValueError, 'guidance fingerprint'):
                sync.review_sources()

    def test_production_or_assessment_permission_cannot_be_promoted(self):
        from jsonschema import ValidationError
        for flag in ('production_approved', 'assessment_model_allowed', 'default_retrieval'):
            def mutate(path, raw):
                if path == 'release/rag-review.json':
                    value = json.loads(raw); value[flag] = True
                    return json.dumps(value).encode()
                return raw
            with self.subTest(flag=flag), patch.object(sync, 'committed', side_effect=self.edited_read(mutate)):
                with self.assertRaises((ValueError, ValidationError)):
                    sync.review_sources()

    def test_unmarked_title_and_fenced_headings_are_preserved(self):
        text = 'Source title\n\nA fictional teaching example.\n\n## Code\n```html\n# Literal text\n<p>Example</p>\n```\n\n### Verify\nNot observed.\n'
        asset = {'source_id':'AAET-S001', 'path':'AAET_User_Evidence_Guide.md', 'selection_role':'review_only', 'authority':'pilot_guidance_not_assessment_evidence', 'declared_source_status':'unknown'}
        doc, chunks = sync.make_records(asset, text, 'a'*40, '1.0.0-review.5')
        self.assertEqual(doc['text'], text)
        self.assertEqual([r['heading_path'][-1] for r in chunks], ['Source title','Code','Verify'])
        self.assertIn('# Literal text', chunks[1]['text'])
        self.assertEqual(chunks[0]['source_start_line'], 1)
        with self.assertRaisesRegex(ValueError, 'code fence'):
            sync.make_records(asset, text+'```', 'a'*40, '1.0.0-review.5')

    def test_modified_payload_is_refused_before_upload(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp) / 'actual'; folder.mkdir()
            for name in sync.MANAGED:
                (folder/name).write_bytes(b'altered')
            def build(expected, target):
                for name in sync.MANAGED:
                    (expected/name).write_bytes(b'expected')
                return {}, 'source'
            with patch.object(sync, 'verify_public_source'), patch.object(sync, 'build', side_effect=build):
                with self.assertRaisesRegex(ValueError, 'differs from'):
                    sync.publish(folder, sync.TARGET, 'hf_test')

if __name__ == '__main__':
    unittest.main()
