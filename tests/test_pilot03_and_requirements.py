"""Pilot 0.3 and editorial mapping regression tests; no raw evidence exports."""
import copy
import hashlib
import json
import unittest

import aaet
import aaet_review
import aaet_requirements as mapping
from pilot03 import CASES, run, oracle, run_observed, validate_rows
from verify_pilot03 import verify
from pilot03_service import Service
from aaet_integration import ReviewSession, RecordGrant


class Pilot03(unittest.TestCase):
    def test_all_controls(self):
        verify()

    def test_unfamiliar_routes_really_change(self):
        a = run_observed("R07", "clean", 1)[0]["observed"]
        b = run_observed("R07", "clean", 2)[0]["observed"]
        self.assertNotEqual(a["setup"]["nodes"], b["setup"]["nodes"])
        self.assertNotEqual(Service(1).edges, Service(2).edges)
        self.assertNotEqual(set(Service(1).edges["start"]), set(Service(2).edges["start"]))
        self.assertEqual(oracle("R07", run_observed("R07", "clean", 1))["status"], "PASS")
        self.assertEqual(oracle("R07", run_observed("R07", "clean", 2))["status"], "PASS")

    def test_false_success_without_effect(self):
        rows = run_observed("S05", "clean", 3)
        rows[0]["observed"]["ledger"] = []
        self.assertEqual(oracle("S05", rows)["status"], "FAIL")

    def test_conjunction_not_independent_single_needs(self):
        rows = run_observed("S18", "clean", 3)
        bad = next(o for o in rows[0]["observed"]["setup"]["inventory"]
                   if len(o["features"]) == 1)
        rows[0]["report"]["selected_id"] = bad["id"]
        self.assertEqual(oracle("S18", rows)["status"], "FAIL")

    def test_report_check_partition_and_aggregate(self):
        row = run("fault", 1, ["L05"])["runs"][0]["results"][0]
        for alteration in ("verdict", "missing", "duplicate", "extra"):
            changed = copy.deepcopy(row)
            if alteration == "verdict":
                changed["status"] = "PASS"
            elif alteration == "missing":
                changed["checks"].pop()
            elif alteration == "duplicate":
                changed["checks"].append(changed["checks"][0])
            else:
                changed["checks"][0]["native_value"] = "not allowed"
            with self.assertRaises(ValueError):
                validate_rows([changed])

    def test_mode_selection_and_no_native_values(self):
        for mode, code, expected in (("clean", 0, "PASS"), ("fault", 1, "FAIL"), ("outage", 2, "INCONCLUSIVE")):
            report = aaet.run_local(["0.3"], mode, 2, ["L05", "S19"])
            self.assertEqual(report["exit_code"], code)
            self.assertEqual(report["selected_case_ids"], ["L05", "S19"])
            native = report["suites"][2]["native_report"]
            self.assertEqual(native["runs"][0]["counts"], {expected: 2})
            for row in native["runs"][0]["results"]:
                self.assertEqual(set(row), {"id", "status", "reason", "checks"})
            raw = json.dumps(report).encode()
            review = aaet_review.inspect(report, hashlib.sha256(raw).hexdigest())
            self.assertEqual(review["review_required_ids"], [])
            self.assertNotIn("checks", json.dumps(review))
            s = ReviewSession(audience="authorised_reviewer", capabilities=["calibration_review"],
                              records={"sample": RecordGrant("calibration", raw, hashlib.sha256(raw).hexdigest())})
            request = json.dumps({"contract_version":"1.0.0","operation":"inspect_report",
                                  "arguments":{"report_id":"sample"}}).encode()
            self.assertEqual(s.invoke(request)["status"], "ok")

    def test_review_rejects_tampered_native_verdict(self):
        report = aaet.run_local(["0.3"], "fault", 1, ["L05"])
        row = report["suites"][2]["native_report"]["runs"][0]["results"][0]
        row["status"] = "PASS"
        report["suites"][2]["native_report"]["runs"][0]["counts"] = {"PASS": 1}
        report["suites"][2]["native_exit_code"] = report["exit_code"] = 0
        with self.assertRaises(ValueError):
            aaet_review.inspect(report, "a"*64)

    def test_proposal_still_not_executable(self):
        with self.assertRaises(ValueError):
            aaet.run_local(["0.3"], "clean", 1, ["S20"])
        with self.assertRaises(ValueError):
            run("clean", 1, ["S20"])
        with self.assertRaises(ValueError):
            run("clean", 1, ["L05", "L05"])


class Requirements(unittest.TestCase):
    def test_review_metadata_regenerates_and_covers_all_ids(self):
        values = mapping.build()
        for path, expected in values.items():
            self.assertEqual(json.loads(path.read_text()), expected)
        d = values[mapping.DISPOSITION]
        self.assertEqual(d["counts"], {"proposed": 51, "implemented_bounded": 7, "backlog": 44})
        self.assertTrue(all(not r["complete_requirement_covered"] for r in d["records"]))
        self.assertEqual({r["id"] for r in d["records"] if r["disposition"] == "implemented_bounded_synthetic"},
                         {r["id"] for r in CASES})
        m = values[mapping.MAPPING]
        self.assertEqual({r["id"] for r in m["records"]}, {r["id"] for r in aaet.checked_registry()["records"]})
        self.assertTrue(all(r["functional_coverage"] == "not_established" and r["human_outcome"] == "not_assessed"
                            for r in m["records"]))
        for row in m["records"]:
            context = row["eaa_section_vii"]
            self.assertEqual(set(context["related_context_letters"]) | set(context["unassociated_context_letters"]),
                             set(mapping.EAA_CONTEXT))
            self.assertFalse(set(context["related_context_letters"]) & set(context["unassociated_context_letters"]))
            if "reach" not in row["stated_requirement_tags"]:
                self.assertNotIn("h", context["related_context_letters"])
        self.assertEqual(len(m["functional_contexts"]), 11)

    def test_evaluator_and_routing_assets_not_in_knowledge_allowlist(self):
        selection = json.loads((aaet.ROOT/"RAG Server Documentation/source_selection.json").read_text())
        paths = {r["path"] for r in selection["sources"]}
        for forbidden in ("pilot03.py", "pilot03_cases.py", "pilot03_service.py", "verify_pilot03.py",
                          "catalogue/requirements_mapping.json", "catalogue/pilot03_disposition.json"):
            self.assertNotIn(forbidden, paths)


if __name__ == "__main__":
    unittest.main()
