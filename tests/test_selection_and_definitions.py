import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema import Draft202012Validator, ValidationError

import aaet
import aaet_definition_manifest as definitions
import aaet_registry as registry
from aaet_selection import discover, plan, select_cases
from pilot02_cases import CASES
from pilot03_cases import CASES as CASES03

ROOT = registry.ROOT

def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

def validate(name, instance):
    schema = read("schemas/" + name + ".schema.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(instance)

class Preparation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = aaet.checked_registry()
        cls.definitions = definitions.checked_definitions()

    def test_definition_manifest_and_schema(self):
        validate("test-registry", self.registry)
        validate("test-definition-manifest", self.definitions)
        native = {r["id"]: r for r in read("contract.json")["tests"] + CASES + CASES03}
        self.assertEqual(set(native), {r["id"] for r in self.definitions["definitions"]})
        for row in self.definitions["definitions"]:
            self.assertEqual(row["access_class"], "review_metadata")
            self.assertFalse(row["contains_answer_values"])
            self.assertNotIn("native_definition", row)
            self.assertTrue(set(("expected", "expect", "audit", "fault", "phases", "actions", "trap")).isdisjoint(row))
            self.assertEqual(row["record_sha256"], definitions.record_digest(native[row["id"]]))
            self.assertEqual(row["source"]["record_id"], row["id"])
            self.assertEqual(row["criteria"], native[row["id"]]["criteria"])
            for observation in row["required_observations"]:
                self.assertTrue(set(observation["native_fields"]) <= set(native[row["id"]]))
        for suite, files in self.definitions["dependencies"].items():
            for name, digest in files.items():
                self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest)
        for row in self.registry["records"]:
            self.assertNotIn("native_definition", row)
        self.assertFalse(self.definitions["contains_answer_values"])
        self.assertFalse(self.definitions["default_retrieval"])
        inventory = read("RAG Server Documentation/source_selection.json")
        paths = {s["path"] for s in inventory["sources"]}
        self.assertNotIn("catalogue/test_definition_manifest.json", paths)
        self.assertNotIn("catalogue/selection_profiles.json", paths)
        altered = copy.deepcopy(self.definitions)
        altered["definitions"][0]["suite"] = "0.3"
        with self.assertRaises(ValidationError):
            validate("test-definition-manifest", altered)

    def test_filters_are_conjunctive_and_not_coverage(self):
        rows = discover(self.registry, tasks=["verify"], needs=["step_free_route"],
                        risks=["access_requirement_loss"], status="executable_pilot")
        self.assertIn("S01", {row["id"] for row in rows})
        self.assertIn("M01", {row["id"] for row in rows})
        self.assertNotIn("R05", {row["id"] for row in rows})
        self.assertTrue(all(row["executable"] for row in rows))
        self.assertEqual(discover(self.registry, needs=["vision"]), [])
        self.assertEqual(discover(self.registry, needs=["photosensitivity"]), [])
        self.assertEqual(discover(self.registry, criteria=["nonexistent"]), [])
        with self.assertRaises(ValueError):
            discover(self.registry, risks=["made_up_risk"])
        with self.assertRaises(ValueError):
            discover(self.registry, ids=["missing"])
        with self.assertRaises(ValueError):
            discover(self.registry, needs="privacy")
        with self.assertRaises(ValueError):
            discover(self.registry, needs=["privacy", "privacy"])

    def test_plan_separates_candidates_and_priority(self):
        draft = plan(self.registry, ids=["I02", "S20"])
        validate("selection-plan", draft)
        validate("selection-request", draft["filters"])
        self.assertEqual([r["id"] for r in draft["selected"]], ["I02"])
        self.assertEqual([r["id"] for r in draft["candidate_only"]], ["S20"])
        self.assertEqual(len(draft["not_selected_executable_ids"]), 42)
        self.assertEqual(draft["registry_sha256"], self.definitions["registry_sha256"])
        all_candidates = plan(self.registry, status="proposal_only")
        self.assertEqual(len(all_candidates["candidate_only"]), 44)
        self.assertEqual([r["proposal_priority"] for r in all_candidates["candidate_only"][:8]], list(range(8, 16)))
        self.assertTrue(all(r["proposal_priority"] is None for r in all_candidates["candidate_only"][8:]))
        self.assertTrue(all_candidates["no_executable_match"])
        self.assertEqual(len(all_candidates["not_selected_executable_ids"]), 43)
        self.assertTrue(plan(self.registry, needs=["photosensitivity"])["no_executable_match"])

    def test_selection_request_and_calibration_schema_reject_unsafe_inputs(self):
        validate("selection-request", {"ids": ["I02"], "status": "executable_pilot"})
        validate("calibration-request", {"suites": ["0.1", "0.2"], "mode": "clean", "repeat": 1, "case_ids": ["I02", "M01"]})
        for bad in ({"suites": ["0.4"], "mode": "clean", "repeat": 1},
                    {"suites": ["0.1"], "mode": "clean", "repeat": 0},
                    {"suites": ["0.1"], "mode": "clean", "repeat": 1, "url": "https://example.com"},
                    {"suites": ["0.1"], "mode": "clean", "repeat": 1, "case_ids": []}):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                validate("calibration-request", bad)

    def test_invalid_selection_never_executes(self):
        for ids in (["I02", "S19"], ["I02", "I02"], ["M01"], ["does-not-exist"], []):
            with self.subTest(ids=ids), patch("aaet.subprocess.run") as process:
                with self.assertRaises(ValueError):
                    aaet.run_local(["0.1"], "clean", 1, ids)
                process.assert_not_called()
        for suites, mode, repeat in (([], "clean", 1), (["0.4"], "clean", 1),
                                    (["0.1"], "target", 1), (["0.1"], "clean", 0)):
            with self.subTest(suites=suites, mode=mode, repeat=repeat), patch("aaet.subprocess.run") as process:
                with self.assertRaises(ValueError):
                    aaet.run_local(suites, mode, repeat)
                process.assert_not_called()

    def test_targeted_calibration_preserves_native_results_and_scope(self):
        for mode, expected_code, expected in [("clean", 0, "PASS"), ("fault", 1, "FAIL"),
                                                ("outage", 2, "INCONCLUSIVE")]:
            with self.subTest(mode=mode):
                report = aaet.run_local(["0.2", "0.1"], mode, 2, ["M01", "I02"])
                validate("calibration-report", report)
                self.assertEqual(report["selected_case_ids"], ["I02", "M01"])
                self.assertEqual(report["exit_code"], expected_code)
                for item, count in zip(report["suites"], (24, 12, 7), strict=True):
                    selected = item["selected_case_ids"]
                    if item["suite"] == "0.3":
                        self.assertEqual(item["execution"], "not_selected")
                        self.assertEqual(item["not_evaluated"], item["case_ids"])
                        continue
                    self.assertEqual(len(selected), 1)
                    self.assertEqual(len(item["not_selected_case_ids"]), count - 1)
                    self.assertEqual(item["not_evaluated"], item["not_selected_case_ids"])
                    self.assertEqual(item["native_report"]["selected_case_ids"], selected)
                    for run in item["native_report"]["runs"]:
                        self.assertEqual(run["counts"], {expected: 1})
                        self.assertEqual([row["id"] for row in run["results"]], selected)
                    if item["suite"] == "0.1":
                        from assess import digest
                        contract = read("contract.json")
                        self.assertEqual(item["native_report"]["contract_sha256"], digest(contract))
                        subset = dict(contract, tests=select_cases(contract["tests"], selected))
                        self.assertEqual(item["native_report"]["selected_contract_sha256"], digest(subset))
                self.assertEqual(len(report["proposal_ids_not_executable"]), 44)
        single = aaet.run_local(["0.1", "0.2"], "clean", 1, ["I02"])
        validate("calibration-report", single)
        self.assertEqual(single["suites"][1]["execution"], "not_selected")
        self.assertEqual(len(single["suites"][1]["not_evaluated"]), 12)
        self.assertNotIn("native_report", single["suites"][1])

    def test_unavailable_selected_case_is_not_pass(self):
        with patch("aaet.subprocess.run", side_effect=OSError):
            result = aaet.run_local(["0.1", "0.2"], "clean", 1, ["I02"])
        validate("calibration-report", result)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(result["suites"][0]["execution"], "unavailable")
        self.assertEqual(len(result["suites"][0]["not_evaluated"]), 24)
        self.assertNotIn("native_report", result["suites"][0])

    def test_cli_unknown_candidate_and_native_wrong_suite(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "no-report.json"
            for script, args in [("aaet.py", ["run","--id","S20"]),
                                 ("assess.py", ["--case-id","M01"]),
                                 ("pilot02.py", ["--case-id","I02"])]:
                command = [sys.executable, str(ROOT / script)] + args + ["--output", str(output)]
                result = subprocess.run(command, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(output.exists())

if __name__ == "__main__":
    unittest.main()
