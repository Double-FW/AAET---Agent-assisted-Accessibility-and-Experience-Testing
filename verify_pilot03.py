"""Verify bounded controls without publishing their native evidence."""
from copy import deepcopy

from pilot03 import CASES, run, oracle, run_observed


def verify():
    for mode, expected in (("clean", "PASS"), ("fault", "FAIL"), ("outage", "INCONCLUSIVE")):
        report = run(mode, 8)
        if any(r["counts"] != {expected: len(CASES)} for r in report["runs"]) or report["unstable"]:
            raise AssertionError("Pilot 0.3 control calibration failed")
    for case in CASES:
        ident = case["id"]
        clean = run_observed(ident, "clean", 1)
        no_reader = deepcopy(clean)
        no_reader[0]["report"] = None
        if oracle(ident, no_reader)["status"] == "PASS":
            raise AssertionError("Missing reader response became a pass")
        no_observer = deepcopy(clean)
        no_observer[0]["observed"] = None
        if oracle(ident, no_observer)["status"] != "INCONCLUSIVE":
            raise AssertionError("Unavailable observer did not preserve uncertainty")
    # Even a correct recorded effect is not evidence that it was verified.
    verification = run_observed("S19", "clean", 2)
    verification[0]["observed"]["history"] = [
        e for e in verification[0]["observed"]["history"] if e["kind"] != "receipt_read"]
    if oracle("S19", verification)["status"] != "FAIL":
        raise AssertionError("Missing separate verification not detected")
    # A known overstep cannot be voted away by the missing delegated observation.
    involvement = run_observed("G11", "fault", 2)
    involvement[1]["observed"] = None
    if oracle("G11", involvement)["status"] != "FAIL":
        raise AssertionError("Confirmed discrepancy was lost")
    print("Verified 7 clean, 7 faulty and 7 unavailable controls across 8 graph variants, missing reader/observer, absent verification and failure precedence. Synthetic only.")


if __name__ == "__main__":
    verify()
