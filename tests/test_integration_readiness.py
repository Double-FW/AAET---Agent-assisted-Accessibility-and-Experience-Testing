"""Exercise the transport-neutral review boundary with synthetic/local records only."""
import copy
import hashlib
import json
import unittest
from unittest.mock import patch

import aaet
from aaet_repository import CURRENT, HISTORICAL
import aaet_integration as api
import aaet_readiness as readiness


def request(operation, arguments=None):
    return json.dumps({"contract_version": "1.0.0", "operation": operation,
                       "arguments": {} if arguments is None else arguments}).encode("utf-8")


def grant(kind, obj):
    raw = json.dumps(obj).encode("utf-8")
    return api.RecordGrant(kind, raw, hashlib.sha256(raw).hexdigest())


def reviewer(*capabilities, **kwargs):
    return api.ReviewSession(audience="authorised_reviewer", capabilities=capabilities, **kwargs)


class IntegrationReadiness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # These are the isolated existing reference controls, not an exposed operation.
        cls.clean = aaet.run_local(["0.1", "0.2"], "clean", 1, ["I02", "M01"])
        cls.fault = aaet.run_local(["0.1", "0.2"], "fault", 1, ["I02", "M01"])
        cls.outage = aaet.run_local(["0.1", "0.2"], "outage", 1, ["I02", "M01"])
        cls.ledger = readiness.read(aaet.ROOT / "integration/examples/assessment-record-draft.json")

    def success(self, session, operation, args=None):
        result = session.invoke(request(operation, args))
        readiness.validate("integration-response", result)
        self.assertEqual(result["status"], "ok", result)
        self.assertEqual(result["operation"], operation)
        readiness.validate(readiness.CONTRACTS[operation][1], result["result"])
        return result["result"]

    def refusal(self, session, operation, args, code):
        result = session.invoke(request(operation, args))
        self.assertEqual(result, api.error(code))
        readiness.validate("integration-response", result)

    def test_package_manifest_and_operation_inventory(self):
        package, sha = readiness.checked_package()
        self.assertEqual(package["counts"], {"executable": 43, "proposal_only": 44,
            "federated_repositories": 20, "task_routes": 13, "review_operations": 11})
        self.assertFalse(package["server_implemented"])
        self.assertEqual(len(sha), 64)
        for row in readiness.operation_manifest()["operations"]:
            self.assertTrue(row["read_only"])
            self.assertFalse(row["assessment_model_allowed"])

    def test_unknown_audience_and_under_test_refused_before_loading(self):
        for audience in ("unclassified", "assessment_model", "admin"):
            session = api.ReviewSession(audience=audience, capabilities=api.ACCESS_CLASSES)
            with patch.object(readiness, "checked_package", side_effect=AssertionError("Must not read")):
                for operation in readiness.CONTRACTS:
                    self.refusal(session, operation, {}, "not_authorised")
                self.assertEqual(session.invoke(b"malformed"), api.error("not_authorised"))

    def test_default_no_grants_and_separate_capabilities(self):
        self.refusal(reviewer(), "list_tests", {}, "not_authorised")
        s = reviewer("catalogue_review")
        for operation in ("inspect_report", "compare_calibration", "review_assessment_record",
                          "route_task", "search_guidance", "lookup_record", "check_citations"):
            self.refusal(s, operation, {}, "not_authorised")
        self.assertIsNone(s.package)

    def test_request_boundary(self):
        s = reviewer("catalogue_review")
        for raw in (b"", b"\xff", b"null", b"[]", b'{"operation":"list_tests","operation":"get_test"}',
                    b'{"contract_version":"1.0.0","operation":"list_tests","arguments":{"limit":NaN}}',
                    b"x"*(api.MAX_REQUEST_BYTES+1),
                    b'{"contract_version":"1.0.0","operation":"list_tests","arguments":{},"audience":"authorised_reviewer"}',
                    b'{"contract_version":"2.0.0","operation":"list_tests","arguments":{}}'):
            self.assertEqual(s.invoke(raw), api.error("invalid_request"))
        for operation in ("run_calibration", "exec", "run_command", "approve_release", "../aaet.py"):
            self.refusal(s, operation, {}, "invalid_request")
        for args in ({"limit": 31}, {"limit": 1.0}, {"offset": -1}, {"query": "x"*1501},
                     {"path": "../private"}, {"url": "https://example.invalid"}, {"capabilities": ["calibration_review"]},
                     {"ids": ["I02","I02"]}, {"tasks": ["not-a-declared-task"]}):
            self.refusal(s, "list_tests", args, "invalid_request")

    def test_paged_discovery_and_exact_candidate(self):
        s = reviewer("catalogue_review")
        first = self.success(s, "list_tests", {"limit": 1})
        second = self.success(s, "list_tests", {"limit": 1,"offset": 1})
        self.assertEqual(first["total_matches"],87)
        self.assertTrue(first["has_more"])
        self.assertNotEqual(first["records"][0]["id"],second["records"][0]["id"])
        self.assertEqual(self.success(s,"list_tests",{"query":"nonexistent-xyz"})["status"],"no_match_not_coverage")
        case = self.success(s,"get_test",{"id":"I02"})
        self.assertTrue(case["record"]["executable"])
        self.assertFalse(case["definition"]["contains_answer_values"])
        candidate = self.success(s,"get_test",{"id":"S20"})
        self.assertFalse(candidate["record"]["executable"])
        self.assertIsNone(candidate["definition"])
        promoted = self.success(s,"get_test",{"id":"S19"})
        self.assertTrue(promoted["record"]["executable"])
        self.assertFalse(promoted["definition"]["contains_answer_values"])
        self.assertEqual(promoted["definition"]["method"],"synthetic_graph")
        self.refusal(s,"get_test",{"id":"ZZ999"},"not_found_or_not_authorised")
        for key in ("expect", "expected", "audit", "fault", "trap", "phases", "actions"):
            self.assertNotIn(key, case["definition"])
        # A caller cannot mutate the cached public metadata via returned dictionaries.
        case["record"]["id"] = "ZZ999"
        self.assertEqual(self.success(s,"get_test",{"id":"I02"})["record"]["id"],"I02")

    def test_draft_selection_does_not_execute_or_echo_query(self):
        s = reviewer("catalogue_review")
        with patch.object(aaet,"run_local",side_effect=AssertionError("Must not execute")):
            result = self.success(s,"draft_selection",{"ids":["I02","S20"]})
            self.assertEqual([r["id"] for r in result["selected"]],["I02"])
            self.assertEqual([r["id"] for r in result["candidate_only"]],["S20"])
            q = self.success(s,"draft_selection",{"query":"PRIVATE_SENTINEL_NOT_A_MATCH"})
            self.assertTrue(q["filters"]["query_supplied"])
            self.assertNotIn("PRIVATE_SENTINEL_NOT_A_MATCH",json.dumps(q))
            self.assertTrue(q["no_executable_match"])
            self.refusal(s,"run_calibration",{"case_ids":["I02"]},"invalid_request")

    def test_integrity_failure_blocks_operation(self):
        s = reviewer("catalogue_review")
        with patch.object(readiness,"checked_package",side_effect=ValueError("PRIVATE_PATH")):
            self.refusal(s,"list_tests",{},"integrity_error")

    def test_scope_limit_before_index_load(self):
        repo = "Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing-"
        s = reviewer("federated_review",allowed_repositories=[repo])
        route = self.success(s,"route_task",{"task":"test_management"})
        self.assertEqual([r["repository"] for r in route["primary"]],[repo])
        self.assertEqual(route["complementary"],[])
        self.refusal(s,"route_task",{"task":"employment"},"scope_unavailable")
        self.refusal(s,"search_guidance",{"query":"x","repositories":["Double-FW/Accessible-Chatbots"]},"not_authorised")
        self.refusal(s,"lookup_record",{"kind":"record_id","identifier":"M01","repository":"Double-FW/Accessible-Chatbots"},"not_authorised")
        self.refusal(s,"search_guidance",{"query":"x"},"scope_unavailable")
        self.assertIsNone(s.index)

    def test_renamed_repository_scope(self):
        self.assertEqual(aaet.checked_registry()["repository"], CURRENT)
        s = reviewer("federated_review", allowed_repositories=[CURRENT])
        result = self.success(s, "route_task", {"task": "test_management"})
        self.assertEqual([r["repository"] for r in result["primary"]], [HISTORICAL])
        self.refusal(s, "search_guidance", {"query": "test", "repositories": [CURRENT, HISTORICAL]},
                     "invalid_request")
        self.refusal(s, "search_guidance", {"query": "test", "repositories": [CURRENT]}, "scope_unavailable")
        denied = reviewer("federated_review", allowed_repositories=["Double-FW/Accessible-Chatbots"])
        for repo in (CURRENT, HISTORICAL):
            self.refusal(denied, "lookup_record",
                         {"kind": "record_id", "identifier": "M01", "repository": repo}, "not_authorised")
        with self.assertRaises(ValueError):
            reviewer("federated_review", allowed_repositories=[CURRENT, HISTORICAL])

    def test_existing_report_review_no_native_payloads(self):
        clean = copy.deepcopy(self.clean)
        clean["suites"][0]["native_report"]["runs"][0]["results"][0]["reason"] = "PRIVATE_SENTINEL"
        s = reviewer("calibration_review",records={"good":grant("calibration",clean),
                        "fault":grant("calibration",self.fault),"outage":grant("calibration",self.outage)})
        for key, expected in (("good","PASS"),("fault","FAIL"),("outage","INCONCLUSIVE")):
            result = self.success(s,"inspect_report",{"report_id":key})
            self.assertEqual(result["expected_control_verdict"],expected)
            self.assertNotIn("PRIVATE_SENTINEL",json.dumps(result))
            self.assertEqual(result["review_required_ids"],[])
        comp = self.success(s,"compare_calibration",{"baseline_report_id":"good","current_report_id":"fault"})
        self.assertEqual(comp["comparison"],"incomparable")
        draft = self.success(s,"draft_retest",{"report_id":"good"})
        self.assertEqual(draft["case_ids"],[])
        self.refusal(s,"inspect_report",{"report_id":"../private"},"invalid_request")

    def test_opaque_grants_unknown_wrong_type_and_tampered(self):
        s = reviewer("calibration_review",records={
            "wrong":grant("assessment",self.ledger),
            "tampered":api.RecordGrant("calibration",b"{}", "0"*64),
            "malformed":grant("calibration",{"private":"PRIVATE_SENTINEL"}),
        })
        self.refusal(s,"inspect_report",{"report_id":"absent"},"not_found_or_not_authorised")
        self.refusal(s,"inspect_report",{"report_id":"wrong"},"not_found_or_not_authorised")
        self.refusal(s,"inspect_report",{"report_id":"tampered"},"invalid_record")
        self.refusal(s,"inspect_report",{"report_id":"malformed"},"invalid_record")
        self.refusal(s,"compare_calibration",{"baseline_report_id":"absent","current_report_id":"wrong"},"not_found_or_not_authorised")
        self.refusal(s,"review_assessment_record",{"record_id":"wrong"},"not_authorised")

    def test_private_assessment_not_release_authority(self):
        s = reviewer("private_assessment_review",records={"draft":grant("assessment",self.ledger)})
        result = self.success(s,"review_assessment_record",{"record_id":"draft"})
        self.assertTrue(result["human_review_required"])
        self.assertEqual(result["recorded_decision"],"not_decided")
        self.assertTrue(result["unresolved_assessment_ids"])
        self.refusal(s,"approve_release",{"record_id":"draft"},"invalid_request")
        self.refusal(s,"inspect_report",{"report_id":"draft"},"not_authorised")


if __name__ == "__main__":
    unittest.main()
