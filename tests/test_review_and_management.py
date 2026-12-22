"""Challenge the review boundary, not actual product or participant outcomes."""
import collections
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

import aaet
import aaet_review as review


def inspect(report, suffix=""):
    content = json.dumps(report, sort_keys=True).encode() + suffix.encode()
    output = review.inspect(report, hashlib.sha256(content).hexdigest())
    review.validate_schema("calibration-review", output)
    return output


def refresh_counts(report):
    codes = []
    for item in report["suites"]:
        if item["execution"] != "reported":
            if item["execution"] == "unavailable":
                codes.append(2)
            continue
        native = item["native_report"]
        ids = item["selected_case_ids"]
        statuses = set()
        for run in native["runs"]:
            run["counts"] = dict(collections.Counter(r["status"] for r in run["results"]))
            statuses.update(run["counts"])
        native["unstable"] = [ident for j, ident in enumerate(ids)
                              if len({r["results"][j]["status"] for r in native["runs"]}) > 1]
        item["native_exit_code"] = aaet.verdict(statuses)
        codes.append(item["native_exit_code"])
    report["exit_code"] = 1 if 1 in codes else 2 if 2 in codes else 0


def alter(report, status, repeats=(0, 1)):
    modified = copy.deepcopy(report)
    for i in repeats:
        modified["suites"][0]["native_report"]["runs"][i]["results"][0]["status"] = status
    refresh_counts(modified)
    return modified


class CalibrationReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = {mode: aaet.run_local(["0.1", "0.2"], mode, 2, ["I02", "M01"])
                       for mode in review.EXPECTED}
        cls.clean = cls.reports["clean"]

    def test_control_modes_not_product_results(self):
        for mode, report in self.reports.items():
            result = inspect(report)
            self.assertEqual(result["expected_control_verdict"], review.EXPECTED[mode])
            self.assertEqual(result["review_required_ids"], [])
            self.assertEqual(sum(r["state"] == "as_expected" for r in result["cases"]), 2)
            self.assertEqual(sum(r["state"] == "not_selected" for r in result["cases"]), 41)
            self.assertEqual(len(result["proposal_ids_not_executable"]), 44)
            self.assertEqual(result["provenance"], "matches_checkout_not_authenticated")
            plan = review.retest_plan(result)
            review.validate_schema("calibration-retest-plan", plan)
            self.assertEqual(plan["case_ids"], [])

    def test_full_scope(self):
        result = inspect(aaet.run_local(list(aaet.RUNNERS), "clean", 1))
        self.assertEqual(len(result["selected_case_ids"]), 43)
        self.assertFalse(result["review_required_ids"])

    def test_unexpected_and_unstable_are_distinct(self):
        for mode, status in (("clean", "FAIL"), ("fault", "PASS"), ("outage", "PASS")):
            changed = alter(self.reports[mode], status)
            result = inspect(changed)
            self.assertEqual(result["review_required_ids"], ["I02"])
            case = next(r for r in result["cases"] if r["id"] == "I02")
            self.assertEqual(case["state"], "unexpected")
        result = inspect(alter(self.clean, "INCONCLUSIVE", (0,)))
        self.assertEqual(next(r for r in result["cases"] if r["id"] == "I02")["state"], "unstable")
        plan = review.retest_plan(result)
        review.validate_schema("calibration-retest-plan", plan)
        self.assertEqual(plan["case_ids"], ["I02"])

    def test_unavailable_is_not_an_observed_inconclusive(self):
        changed = copy.deepcopy(self.clean)
        item = changed["suites"][0]
        del item["native_report"], item["native_exit_code"]
        item.update(execution="unavailable", reason="OSError", not_evaluated=item["case_ids"])
        refresh_counts(changed)
        result = inspect(changed)
        case = next(r for r in result["cases"] if r["id"] == "I02")
        self.assertEqual((case["state"], case["observations"]), ("runner_unavailable", []))
        comparison = review.compare(inspect(self.clean), result)
        self.assertEqual(next(r for r in comparison["cases"] if r["id"] == "I02")["change"],
                         "missing_evidence")

    def test_review_copies_no_native_details(self):
        changed = copy.deepcopy(self.clean)
        changed["suites"][0]["native_report"]["runs"][0]["results"][0]["reason"] = "PRIVATE_SENTINEL"
        result = inspect(changed)
        self.assertNotIn("PRIVATE_SENTINEL", json.dumps(result))
        observation = next(r for r in result["cases"] if r["id"] == "I02")["observations"][0]
        self.assertEqual(set(observation), {"repeat", "verdict", "pointer"})
        value = changed
        for step in observation["pointer"].strip("/").split("/"):
            value = value[int(step)] if isinstance(value, list) else value[step]
        self.assertEqual(value["id"], "I02")

    def test_reject_malformed_or_stale_reports(self):
        changes = [
            lambda r: r.update(registry_sha256="0"*64),
            lambda r: r.update(wrapper_sha256="0"*64),
            lambda r: r.update(definition_manifest_sha256="0"*64),
            lambda r: r.update(exit_code=1),
            lambda r: r.update(scope="actual product"),
            lambda r: r.update(selected_case_ids=["M01", "I02"]),
            lambda r: r["proposal_ids_not_executable"].pop(),
            lambda r: r["suites"][0]["not_evaluated"].append("I02"),
            lambda r: r["suites"][0].update(runner_sha256="0"*64),
            lambda r: r["suites"][0]["dependency_sha256"].clear(),
            lambda r: r["suites"][0]["native_report"].update(agent="external model"),
            lambda r: r["suites"][0]["native_report"].update(adapter="browser"),
            lambda r: r["suites"][0]["native_report"].update(selected_contract_sha256="0"*64),
            lambda r: r["suites"][0]["native_report"]["runs"][0]["counts"].clear(),
            lambda r: r["suites"][0]["native_report"]["runs"][0]["results"].clear(),
            lambda r: r["suites"][0]["native_report"].update(unstable=["I02"]),
            lambda r: r["suites"][0]["native_report"].pop("selected_case_ids"),
        ]
        for change in changes:
            with self.subTest(change=changes.index(change)):
                r = copy.deepcopy(self.clean)
                change(r)
                with self.assertRaises(ValueError):
                    inspect(r)

    def test_compare_restricts_scope_and_reports_per_case(self):
        before = inspect(self.clean)
        bad = inspect(alter(self.clean, "FAIL"))
        again = inspect(self.clean, "\n")
        for a, b, expected in [(before, bad, "new_discrepancy"), (bad, again, "cleared_discrepancy"),
                               (before, again, "unchanged_expected"),
                               (bad, inspect(alter(self.clean, "FAIL"), "\n"), "persistent_discrepancy"),
                               (before, inspect(alter(self.clean, "FAIL", (0,))), "unstable_review"),
                               (before, before, "incomparable"),
                               (before, inspect(self.reports["fault"]), "incomparable"),
                               (before, inspect(aaet.run_local(["0.1"], "clean", 2, ["I02"])), "incomparable"),
                               (before, inspect(aaet.run_local(["0.1", "0.2"], "clean", 1, ["I02", "M01"])), "incomparable")]:
            result = review.compare(a, b)
            review.validate_schema("calibration-comparison", result)
            self.assertEqual(next(r for r in result["cases"] if r["id"] == "I02")["change"], expected)
        altered = copy.deepcopy(self.clean)
        altered["suites"][0]["native_report"]["python"] = "3.99.0"
        self.assertEqual(review.compare(before, inspect(altered))["comparison"], "incomparable")

    def test_cli_reads_only_local_files_and_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text(json.dumps(self.clean))
            cmd = [sys.executable, str(review.ROOT / "aaet_review.py"), "inspect", str(path)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["source_report_sha256"],
                             hashlib.sha256(path.read_bytes()).hexdigest())
            for invalid in ('{"key": 1, "key": "PRIVATE_SENTINEL"}', '{"key": NaN}', '{}'):
                path.write_text(invalid)
                result = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("PRIVATE_SENTINEL", result.stderr)


def evidence(ident, method="manual", scope="product", independent=True):
    return {"id": ident, "scope": scope, "method": method, "target_version": "fictional-build",
            "context_ref": "fictional-context", "source_ref": "private-evidence-ref",
            "observer_ref": "review-role", "observed_at": "2026-01-01T00:00:00Z",
            "independent": independent, "handling_ref": "private-policy-ref",
            "limitations": "Unit-test placeholder only, no research."}


def assessment(ident, result, ids):
    return {"id": ident, "requirement_ref": "fictional requirement", "context_ref": "fictional-context",
            "measurement": "service_or_agent_observation", "result": result, "evidence_ids": ids,
            "reviewer_ref": "review-role", "rationale": "Unit-test placeholder."}


def record():
    return {"schema_version": "1.0.0", "scope": "authorised_product_assessment",
            "assessment_ref": "unit-test-only", "target_version": "fictional-build",
            "scope_ref": "unit-test-scope", "limitations": "No actual evidence.",
            "evidence": [evidence("E1")],
            "assessments": [assessment("A1", "fail", ["E1"])],
            "findings": [{"id": "F1", "assessment_ids": ["A1"], "category": "accessibility",
                          "impact": "potential", "impact_domain": "human_outcome",
                          "disposition": "linked_defect", "description": "Placeholder.",
                          "reviewer_ref": "review-role", "rationale": "Placeholder."}],
            "defects": [{"id": "D1", "finding_ids": ["F1"], "state": "open", "severity": "unassessed",
                         "priority": "unassigned", "owner_ref": "fix-role", "rationale": "Placeholder.",
                         "retest_assessment_ids": []}],
            "decision": {"state": "not_decided", "reviewer_ref": None, "recorded_at": None,
                         "rationale": "Not an actual decision.", "exceptions": []}}


def assess(r):
    result = review.review_management(r, "a"*64)
    review.validate_schema("assessment-record-review", result)
    return result


def decide(r, state, exceptions=()):
    r["decision"] = {"state": state, "reviewer_ref": "release-role",
                     "recorded_at": "2026-01-03T00:00:00Z", "rationale": "Unit-test placeholder.",
                     "exceptions": list(exceptions)}


def exception(kind, ident):
    return {"kind": kind, "id": ident, "authority_ref": "release-role", "rationale": "Placeholder.",
            "follow_up_ref": "follow-up-role"}


class ManagementReview(unittest.TestCase):
    def test_all_schemas_valid(self):
        for p in (review.ROOT / "schemas").glob("*.json"):
            Draft202012Validator.check_schema(json.loads(p.read_text()))

    def test_open_result_and_defect(self):
        result = assess(record())
        self.assertEqual(result["unresolved_assessment_ids"], ["A1"])
        self.assertEqual(result["open_defect_ids"], ["D1"])
        self.assertTrue(result["human_review_required"])
        self.assertEqual(result["recorded_decision"], "not_decided")
        self.assertNotIn("private-evidence-ref", json.dumps(result))

    def test_reject_synthetic_missing_or_wrong_scope_for_pass_fail(self):
        for e in (evidence("E1", "synthetic_calibration", "synthetic"),
                  evidence("E1", independent=False),
                  dict(evidence("E1"), target_version="other-build"),
                  dict(evidence("E1"), context_ref="other-context")):
            r = record()
            r["evidence"] = [e]
            with self.assertRaises(ValueError):
                assess(r)
        for ids in ([], ["unknown"]):
            r = record()
            r["assessments"][0]["evidence_ids"] = ids
            with self.assertRaises(ValueError):
                assess(r)

    def test_human_outcome_requires_participant_evidence(self):
        r = record()
        r["assessments"][0]["measurement"] = "human_outcome"
        with self.assertRaises(ValueError):
            assess(r)
        r["evidence"][0]["method"] = "participant_qualitative"
        assess(r)
        r = record()
        r["findings"][0]["impact"] = "observed"
        with self.assertRaises(ValueError):
            assess(r)

    def test_timezones_required_and_decision_cannot_predate_evidence(self):
        r = record()
        r["evidence"][0]["observed_at"] = "2026-01-01T00:00:00"
        with self.assertRaises(ValueError):
            assess(r)
        r = record()
        r["assessments"].append(assessment("A2", "pass", ["E1"]))
        decide(r, "approved_with_exceptions", [exception("assessment", "A1"), exception("defect", "D1")])
        r["decision"]["recorded_at"] = "2025-12-31T00:00:00Z"
        with self.assertRaises(ValueError):
            assess(r)

    def test_duplicate_or_dangling_refs(self):
        for field in ("evidence", "assessments", "findings", "defects"):
            r = record()
            r[field].append(copy.deepcopy(r[field][0]))
            with self.assertRaises(ValueError):
                assess(r)
        r = record()
        r["defects"][0]["finding_ids"] = ["missing"]
        with self.assertRaises(ValueError):
            assess(r)

    def test_verified_retest_and_closure(self):
        r = record()
        r["defects"][0]["state"] = "closed_verified"
        with self.assertRaises(ValueError):
            assess(r)
        r["evidence"].append(dict(evidence("E2"), source_ref="new-private-evidence-ref",
                                  observed_at="2026-01-02T00:00:00Z"))
        r["assessments"].append(dict(assessment("A2", "pass", ["E2"]), retest_of="A1"))
        r["defects"][0]["retest_assessment_ids"] = ["A2"]
        decide(r, "approved")
        result = assess(r)
        self.assertEqual(result["superseded_failed_assessment_ids"], ["A1"])
        self.assertEqual(result["open_defect_ids"], [])
        self.assertEqual(result["unresolved_assessment_ids"], [])
        for mutation in ({"source_ref": "private-evidence-ref"}, {"observed_at": "2026-01-01T00:00:00Z"}):
            wrong = copy.deepcopy(r)
            wrong["evidence"][1].update(mutation)
            with self.assertRaises(ValueError):
                assess(wrong)
        for mutation in ({"evidence_ids": ["E1"]}, {"context_ref": "other"},
                         {"requirement_ref": "other"}, {"result": "inconclusive"}, {"retest_of": "A2"}):
            wrong = copy.deepcopy(r)
            wrong["assessments"][1].update(mutation)
            with self.assertRaises(ValueError):
                assess(wrong)

    def test_release_not_inferred_or_silently_approved(self):
        r = record()
        decide(r, "approved")
        with self.assertRaises(ValueError):
            assess(r)
        r["assessments"].append(assessment("A2", "pass", ["E1"]))
        r["assessments"].append(assessment("A3", "not_evaluated", []))
        r["findings"].append(dict(r["findings"][0], id="F2", disposition="open", assessment_ids=["A3"]))
        decide(r, "approved_with_exceptions", [exception("assessment", "A1"), exception("defect", "D1")])
        with self.assertRaises(ValueError):
            assess(r)
        r["decision"]["exceptions"].extend([exception("assessment", "A3"), exception("finding", "F2")])
        result = assess(r)
        self.assertEqual(result["unresolved_assessment_ids"], ["A1", "A3"])
        self.assertEqual(result["open_finding_ids"], ["F2"])
        self.assertEqual(result["recorded_decision"], "approved_with_exceptions")
        r["decision"]["exceptions"].append(exception("defect", "D1"))
        with self.assertRaises(ValueError):
            assess(r)

    def test_template_is_not_a_pass(self):
        path = review.ROOT / "integration" / "examples" / "assessment-record-draft.json"
        result = review.review_management(*review.read_json(path))
        self.assertEqual(result["recorded_decision"], "not_decided")
        self.assertEqual(result["unresolved_assessment_ids"], ["A1"])


if __name__ == "__main__":
    unittest.main()
