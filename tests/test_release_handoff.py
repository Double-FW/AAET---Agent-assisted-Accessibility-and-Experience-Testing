"""Distribution boundary, freshness, version and compatibility regression tests."""
import copy
import json
import re
from urllib.parse import quote, unquote
import subprocess
import unittest
from unittest.mock import Mock, patch

import aaet_release as release


class ReleaseHandoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = release.configuration()
        cls.profiles = release.profiles(cls.config)

    def test_exact_current_ingestion_and_assisting_sources(self):
        rag = self.profiles["rag-review"]
        agent = self.profiles["agent-assistance"]
        self.assertEqual({a["path"] for a in rag["assets"]}, set(release.REVIEW_GUIDANCE))
        self.assertEqual({a["path"] for a in agent["assets"]}, set(release.SOURCE_IDS))
        self.assertEqual({a["source_id"] for a in rag["assets"]}, {"AAET-S001", "AAET-G001"})
        for name, profile in self.profiles.items():
            self.assertFalse(profile["default_retrieval"])
            self.assertFalse(profile["production_approved"])
            self.assertFalse(profile["assessment_model_allowed"])
            self.assertEqual(profile["ingestion_candidates"], name == "rag-review")

    def test_fingerprint_and_separation_detect_tampering(self):
        for name in ("rag-review", "agent-assistance", "test-manager"):
            with self.subTest(name=name):
                altered = copy.deepcopy(self.profiles)
                altered[name]["assets"].append(release.row("contract.json", "evaluator_only"))
                with self.assertRaises(ValueError):
                    release.check_separation(altered)
        altered = copy.deepcopy(self.profiles)
        altered["rag-review"]["assets"][0]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            release.check_separation(altered)
        altered = copy.deepcopy(self.profiles)
        altered["rag-review"]["assets"].pop()
        with self.assertRaises(ValueError):
            release.check_separation(altered)

    def test_legacy_chunks_and_registry_not_guidance(self):
        for path, kind in (
            ("RAG Server Documentation/chunks.jsonl", "review_metadata"),
            ("catalogue/test_registry.json", "review_metadata"),
            ("examples/fault.json", "evaluator_only"),
        ):
            altered = copy.deepcopy(self.profiles)
            altered["rag-review"]["assets"].append(release.row(path, kind))
            with self.assertRaises(ValueError):
                release.check_separation(altered)

    def test_strict_schema_rejects_new_permissions_and_source_ids(self):
        for key, value in (("assessment_model_allowed", True), ("default_retrieval", True),
                           ("production_approved", True), ("new_permission", "execute")):
            altered = copy.deepcopy(self.profiles["rag-review"])
            altered[key] = value
            with self.assertRaises(ValueError):
                release.validate("release-profile", altered)
        altered = copy.deepcopy(self.profiles)
        altered["rag-review"]["assets"][0]["source_id"] = "AAET-G999"
        with self.assertRaises(ValueError):
            release.check_separation(altered)

    def test_path_traversal_and_missing_assets(self):
        for path in ("../README.md", "/tmp/report.json", "guidance/../README.md",
                     "guidance//Testing_and_Evidence.md", "does-not-exist", "release"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                release.safe_path(path)

    def test_historical_expected_divergence_and_frozen_fingerprints(self):
        result = release.historical(self.config)
        self.assertEqual(result["expected_current_drift"], ["README.md"])
        self.assertEqual(result["source_count"], 8)
        self.assertEqual(result["federated_repository_count"], 20)
        self.assertEqual(result["scope"], "frozen_evaluator_benchmark_not_current_retrieval")
        digest = release.file_digest
        with patch("aaet_release.file_digest", side_effect=lambda p:
                   "a"*64 if p.endswith("/chunks.jsonl") else digest(p)):
            with self.assertRaises(ValueError):
                release.historical(self.config)
        git = release.git
        with patch("aaet_release.git", side_effect=lambda *a:
                   "a"*40 if a == ("hash-object", "--", "ADAPTERS.md") else git(*a)):
            with self.assertRaises(ValueError):
                release.historical(self.config)

    def test_existing_contracts_unchanged(self):
        self.assertEqual(release.compatibility()["unchanged_existing_contracts"], 20)
        digest = release.file_digest
        with patch("aaet_release.file_digest", side_effect=lambda p:
                   "0"*64 if p == "schemas/calibration-report.schema.json" else digest(p)):
            with self.assertRaises(ValueError):
                release.compatibility()

    def test_review_version_validation(self):
        self.assertGreater(release.parse_version("1.0.0-review.2"), release.parse_version("1.0.0-review.1"))
        for value in ("1.0.0", "1.0.0-review.0", "01.0.0-review.1", "1.0.0-prod.1"):
            with self.assertRaises(ValueError):
                release.parse_version(value)

    def test_version_regression_against_existing_manifest(self):
        current = {"package_version": "1.0.0-review.1", "new": True}
        old = {"package_version": "1.0.0-review.1", "new": False}
        def git(*args):
            if args[0] == "rev-parse":
                return "a" * 40
            if args == ("ls-tree", "--name-only", "base", "release"):
                return "release"
            if args == ("ls-tree", "--name-only", "base:release"):
                return "manifest.json\nversion.json"
            if args == ("show", "base:release/manifest.json"):
                return json.dumps(old)
            if args[0] == "show":
                return json.dumps(release.read(release.RELEASE / args[1].split("/")[-1]))
            raise AssertionError(args)
        with patch("aaet_release.git", side_effect=git):
            with self.assertRaises(ValueError):
                release.check_version_against("base", current)
            release.check_version_against("base", dict(current, package_version="1.0.0-review.2"))
            release.check_version_against("base", old)

    def test_initial_version_against_pre_release_base(self):
        with patch("aaet_release.git", side_effect=["a"*40, ""]):
            release.check_version_against("base", self.config)

    def test_upstream_read_only_monitor_distinguishes_changed_and_unavailable(self):
        lock = release.read(release.RAG / "federated/corpus_lock.json")
        pins = {release.current_repository(r["repository"]): r["export_revision"] for r in lock["repositories"]}
        names = list(pins)
        def run(cmd, **kwargs):
            self.assertEqual(cmd[:3], ["git", "ls-remote", "--exit-code"])
            self.assertEqual(cmd[-1], "HEAD")
            self.assertTrue(cmd[3].startswith("https://github.com/Double-FW/"))
            self.assertEqual(kwargs["timeout"], 15)
            self.assertEqual(kwargs["env"]["GIT_TERMINAL_PROMPT"], "0")
            name = cmd[3].removeprefix("https://github.com/").removesuffix(".git")
            if name == names[0]:
                raise subprocess.TimeoutExpired(cmd, 15)
            return Mock(stdout=("a"*40 if name == names[1] else pins[name]) + "\tHEAD\n")
        rows = release.upstream_rows(lock, run=run)
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[0]["state"], "unavailable")
        self.assertEqual(rows[1]["state"], "different_head_review_needed")
        self.assertTrue(all(r["state"] == "same_head" for r in rows[2:]))
        bad = copy.deepcopy(lock)
        bad["repositories"][0]["repository"] = "https://unknown.invalid"
        with self.assertRaises(ValueError):
            release.upstream_rows(bad, run=run)

    def test_new_navigation_links_resolve(self):
        for path in ("README.md", "guidance/Testing_and_Evidence.md", "guidance/Agent_Planning.md",
                     "integration/RELEASE_HANDOFF.md", "AGENTS.md", "integration/README.md",
                     "RAG Server Documentation/README.md", "RAG Server Documentation/Task_Prompts.md",
                     "RAG Server Documentation/Evaluation_V2_Results.md",
                     "RAG Server Documentation/Semantic_Trial_Results.md",
                     "RAG Server Documentation/federated/README.md",
                     "RAG Server Documentation/federated/Baseline_Results.md",
                     "RAG Server Documentation/federated/baseline_19/README.md",
                     "release/CHANGELOG.md"):
            source = release.ROOT / path
            for link in re.findall(r"\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
                if "://" in link or link.startswith("#"):
                    continue
                target = source.parent / unquote(link.split("#")[0])
                with self.subTest(path=path, link=link):
                    self.assertTrue(target.exists())

    def test_archived_outputs_are_not_current_package_assets(self):
        base = ("https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing"
                "/blob/24e789da453f989afc69708eca96621b0942b930/")
        changelog = (release.RELEASE / "CHANGELOG.md").read_text(encoding="utf-8")
        profile_paths = {asset["path"] for profile in self.profiles.values()
                         for asset in profile["assets"]}
        for path in (
            "examples/clean.json", "examples/outage.json",
            "RAG Server Documentation/eval_v2_results.json",
            "RAG Server Documentation/semantic_trial_results.json",
            "RAG Server Documentation/federated/baseline_19/results.json",
            "RAG Server Documentation/federated/comparison_19_to_20.json",
        ):
            with self.subTest(path=path):
                self.assertFalse((release.ROOT / path).exists())
                self.assertNotIn(path, profile_paths)
                self.assertIn(base + quote(path) + ")", changelog)
        self.assertTrue((release.ROOT / "examples/fault.json").is_file())
        self.assertIn("examples/fault.json", profile_paths)

    def test_release_files_rebuild_exactly(self):
        outputs = release.build()
        self.assertEqual(len(outputs), 5)
        for path, value in outputs.items():
            self.assertEqual(path.read_bytes(), release.encoded(value))
        data = outputs[release.MANIFEST]
        self.assertEqual(data["counts"]["catalogue_records"], 87)
        self.assertEqual(data["counts"]["executable"], 43)
        self.assertEqual(data["counts"]["proposal_only"], 44)
        self.assertEqual(data["counts"]["operations"], 11)
        self.assertFalse(data["server_implemented"])


if __name__ == "__main__":
    unittest.main()
