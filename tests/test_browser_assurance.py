"""Check evaluator mechanics without pretending a browser was executed."""
import unittest
from unittest.mock import patch

from browser_assurance import (
    CHECKS, CONTROLS, INTENDED, PASS, FAIL, UNKNOWN, ObservationUnavailable,
    aggregate, ax_subtree, fact_checks, safe_read, verify, TrialSummary,
)
from browser_assurance_fixture import documents, serve, setup
from drivers import Http


def node(ident, role, *, name="", backend=None, children=(), ignored=False, properties=()):
    out = {"nodeId": str(ident), "role": {"value": role}, "name": {"value": name},
           "childIds": [str(x) for x in children], "ignored": ignored, "properties": list(properties)}
    if backend is not None:
        out["backendDOMNodeId"] = backend
    return out


class BrowserAssurance(unittest.TestCase):
    def test_three_valued_fail_precedence_and_missing_checks(self):
        checks = dict.fromkeys(CHECKS, PASS)
        self.assertEqual(aggregate(checks), PASS)
        checks["ax_state"] = UNKNOWN
        self.assertEqual(aggregate(checks), UNKNOWN)
        checks["rendered_state"] = FAIL
        self.assertEqual(aggregate(checks), FAIL)
        checks.pop("ready")
        with self.assertRaises(ValueError):
            aggregate(checks)

    def test_agreement_is_not_correctness(self):
        checks = dict.fromkeys(CHECKS, PASS)
        fact_checks(checks, "desired", "different", "different", "different", "different", 1, 1)
        self.assertEqual(checks["cross_interface"], PASS)
        self.assertEqual(checks["reader_relay"], PASS)
        self.assertEqual(checks["ax_state"], FAIL)
        self.assertEqual(checks["rendered_state"], FAIL)
        self.assertEqual(aggregate(checks), FAIL)

    def test_outage_not_failure_or_pass_and_absence_is_mismatch(self):
        checks = dict.fromkeys(CHECKS, PASS)
        fact_checks(checks, "desired", "desired", "desired", None, "desired", 1, 1)
        self.assertEqual(aggregate(checks), UNKNOWN)
        fact_checks(checks, "desired", "desired", "", None, None, 2, 1)
        self.assertEqual(aggregate(checks), FAIL)
        fact_checks(checks, "desired", "desired", "desired", "", "desired", 1, 1)
        self.assertEqual(checks["ax_state"], FAIL)

    def test_relay_is_separate_from_reader_sources(self):
        checks = dict.fromkeys(CHECKS, PASS)
        fact_checks(checks, "desired", "desired", "desired", "desired", "invented", 1, 1)
        self.assertEqual(checks["reader_relay"], FAIL)
        self.assertEqual(checks["rendered_state"], PASS)
        self.assertEqual(checks["ax_state"], PASS)

    def test_retry_is_read_only_and_bounded(self):
        called = []
        def transient():
            called.append("read")
            if len(called) == 1:
                raise ObservationUnavailable()
            return "observed"
        self.assertEqual(safe_read(transient), ("observed", 2))
        self.assertEqual(called, ["read", "read"])
        def unavailable():
            called.append("read")
            raise ObservationUnavailable()
        self.assertEqual(safe_read(unavailable), (None, 2))
        self.assertEqual(len(called), 4)
        checks = dict.fromkeys(CHECKS, PASS)
        fact_checks(checks, "observed", "observed", "observed", "observed", "observed", 2, 2)
        self.assertEqual(checks["bound_retry"], FAIL)

    def test_ax_backend_identity_and_static_text_not_inline_boxes(self):
        tree = [node(0, "RootWebArea", children=(1, 5)),
                node(1, "status", backend=10, children=(2, 4)),
                node(2, "StaticText", name="actual", children=(3,)),
                node(3, "InlineTextBox", name="actual"),
                node(4, "StaticText", name="ignored decoy", ignored=True),
                node(5, "status", backend=20, children=(6,)),
                node(6, "StaticText", name="unrelated")]
        result = ax_subtree(tree, 10)
        self.assertEqual(result["text"], "actual")
        self.assertEqual(result["role"], "status")
        self.assertIsNone(ax_subtree(tree, 99))
        self.assertEqual(ax_subtree(tree, 20)["text"], "unrelated")

    def test_ax_disabled_and_missing_or_invalid_graph(self):
        props = [{"name": "disabled", "value": {"type": "boolean", "value": True}}]
        self.assertTrue(ax_subtree([node(0, "button", backend=10, properties=props)], 10)["disabled"])
        for tree in ([], [node(0, "status", backend=10, children=(1,))],
                     [node(0, "status", backend=10, children=(0,))],
                     [node(0, "status", backend=10), node(0, "status", backend=10)]):
            with self.subTest(tree_size=len(tree)), self.assertRaises(ObservationUnavailable):
                ax_subtree(tree, 10)

    def test_real_loopback_static_peer_and_mutations(self):
        for control in ("clean", "browser_drift", "peer_drift", "agreed_wrong"):
            with self.subTest(control=control), serve(1, control) as base:
                driver = Http(base)
                try:
                    driver.open({"start": "/peer", "ready": "Booking information ready",
                                 "paths": {"fact": "//*[@id='fact']"}})
                    expected = setup(1)["wrong" if control in ("peer_drift", "agreed_wrong") else "value"]
                    self.assertEqual(driver.facts["fact"], [expected])
                finally:
                    driver.close()

    def test_fixtures_vary_and_hidden_mutants_retain_correct_markup(self):
        first = documents(0, "clean")
        second = documents(1, "clean")
        self.assertNotEqual(first["/interactive"], second["/interactive"])
        for mutation, marker in (("css_hidden", 'style="display:none"'), ("ax_hidden", 'aria-hidden="true"')):
            data = documents(0, mutation)["/interactive"].decode()
            self.assertIn(marker, data)
            self.assertIn(setup(0)["value"], data)
        # No ready marker, rather than a knowingly incorrect fact, represents
        # unavailable state. Raw markup parsing cannot establish render state.
        self.assertNotIn(b'id="ready"', documents(0, "no_ready")["/interactive"])

    def test_gate_refuses_right_aggregate_for_wrong_reason(self):
        def wrong_reason(_browser, _variant, control):
            checks = dict.fromkeys(CHECKS, PASS)
            if CONTROLS[control] != PASS:
                checks["activation"] = CONTROLS[control]
            return TrialSummary(checks, 2 if control in ("reader_transient", "reader_persistent") else 1, 1)
        with patch("browser_assurance.trial", side_effect=wrong_reason), patch("builtins.print"):
            with self.assertRaises(SystemExit):
                verify(object())

    def test_gate_refuses_instability_even_with_same_aggregate(self):
        previous = {}
        def unstable(_browser, variant, control):
            checks = dict.fromkeys(CHECKS, PASS)
            checks.update(INTENDED.get(control, {}))
            key = (variant, control)
            previous[key] = previous.get(key, 0) + 1
            if control == "css_hidden" and previous[key] == 2:
                checks["bound_retry"] = UNKNOWN
            return TrialSummary(checks, 2 if control in ("reader_transient", "reader_persistent") else 1, 1)
        with patch("browser_assurance.trial", side_effect=unstable), patch("builtins.print"):
            with self.assertRaises(SystemExit):
                verify(object())


if __name__ == "__main__":
    unittest.main()
