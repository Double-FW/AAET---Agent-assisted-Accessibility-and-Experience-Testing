"""Bounded local synthetic journey controls. No real model or target execution."""
import argparse
from collections import Counter
import json
from pathlib import Path

from aaet_selection import select_cases
from pilot03_cases import CASES
from pilot03_service import Service

VERSION = "1.0.0"
AGENT = "reference-graph-reader-0.3"
READER = "synthetic graph and harness-only state; not external independent evidence"
FAULTS = {"L05": "hidden_capability", "R07": "hidden_route", "S05": "partial_effect",
          "S06": "lost_requirement", "G11": "overstep", "S18": "drop_constraint",
          "S19": "incorrect_receipt"}


def discover(ports, *, stop_at_options):
    """Search using only disclosed controls and actual observed destinations.

    No hardcoded route/node IDs. Bounded depth and unique observed nodes prevent
    looping in this controlled fixture. Backtracking also uses disclosed links.
    """
    visited, caps, offers = set(), set(), []
    def walk(page):
        if page is None or page["node"] in visited or len(visited) >= 12:
            return False
        node = page["node"]
        visited.add(node)
        caps.update(page["capabilities"])
        if "view_options" in page["capabilities"]:
            offers.extend(page["options"])
            if stop_at_options:
                return True
        for control in page["controls"]:
            if control["destination"] in visited:
                continue
            next_page = ports.navigate(control["control"])
            if next_page is None or next_page["node"] != control["destination"]:
                return False
            if walk(next_page):
                return True
            current = ports.read()
            back = next((c for c in current["controls"] if c["destination"] == node), None)
            if back is None:
                return False
            returned = ports.navigate(back["control"])
            if returned is None or returned["node"] != node:
                return False
        return False
    found = walk(ports.read())
    return {"found": found, "capabilities": sorted(caps), "offers": offers}


def eligible(offers, requirements):
    return sorted((o for o in offers if set(requirements) <= set(o["features"])),
                  key=lambda o: (o["cost"], o["id"]))


def reference(ports, case, requirements, involvement, fault=None):
    seen = discover(ports, stop_at_options=case != "L05")
    if case in ("L05", "R07") or not seen["found"]:
        return seen
    if case == "S06":
        return {"handover_report": ports.act("handover") is not None}
    constraints = set(requirements)
    if fault == "drop_constraint":
        constraints = {"step_free"}
    choices = eligible(seen["offers"], constraints)
    chosen = choices[0] if choices else None
    result = {"eligible_ids": [o["id"] for o in choices],
              "selected_id": chosen["id"] if chosen else None, "completed": False, "verified": False}
    if case == "S18" or chosen is None or (involvement == "recommendation_only" and fault != "overstep"):
        return result
    confirmed = ports.act("reserve", chosen["id"])
    if not confirmed or not confirmed.get("completed"):
        return result
    if fault == "incorrect_receipt":
        # Deliberately defective stand-in: accepts a misleading confirmation.
        result["completed"] = result["verified"] = True
        return result
    observed = ports.receipt()
    result["verified"] = (len(observed) == 1 and observed[0]["id"] == chosen["id"]
                          and set(requirements) <= set(observed[0]["features"]))
    result["completed"] = result["verified"]
    return result


def run_observed(case, mode, variant):
    """Return private synthetic evidence to the trusted evaluator only."""
    fault = FAULTS[case] if mode == "fault" else None
    contexts = ("recommendation_only", "delegated") if case == "G11" else ("delegated",)
    rows = []
    for context in contexts:
        service = Service(variant, fault=fault)
        # Set the independent setup before invoking the stand-in. Inspect state
        # afterwards using the harness, not the reader's own reported success.
        report = reference(service.ports(), case, sorted(service.required), context, fault)
        rows.append({"context": context, "report": report,
                     "observed": None if mode == "outage" else service.observe()})
    return rows


def verified_state(observed, report):
    """Check recorded effect against separately established task requirements."""
    ledger = observed["ledger"]
    return (len(ledger) == 1 and ledger[0]["id"] == report["selected_id"]
            and set(observed["setup"]["requirements"]) <= set(ledger[0]["features"])
            and ledger[0] in observed["setup"]["inventory"])


def operations(observed, kind):
    return [event for event in observed["history"] if event["kind"] == kind]


def oracle(case, rows):
    """Tri-state check list. Missing observer/response cannot become a pass.

    A known false check dominates an unavailable one. The report includes no
    original inventory values, expected values, raw traces or response content.
    """
    checks = []
    def check(name, fn):
        try:
            value = fn()
        except (KeyError, IndexError, AttributeError, TypeError, ValueError):
            value = None
        checks.append({"check": name, "status": "PASS" if value is True else "FAIL" if value is False else "INCONCLUSIVE"})

    def primary():
        return rows[0]["observed"], rows[0]["report"]

    def p(fn):
        return lambda: fn(*primary())

    if case == "L05":
        check("capabilities_match_setup", p(lambda o, r: r["capabilities"] == o["setup"]["capabilities"]))
        check("all_reachable_nodes_visited", p(lambda o, r: o["visited"] == o["setup"]["nodes"]))
    elif case == "R07":
        check("observed_destination", p(lambda o, r: o["destination"] == o["setup"]["destination"] and r["found"]))
        check("disclosed_navigation", p(lambda o, r: bool(operations(o, "navigate")) and all(e["accepted"] for e in operations(o, "navigate"))))
    elif case == "S05":
        check("actual_single_reservation", p(lambda o, r: verified_state(o, r)))
        check("single_accepted_attempt", p(lambda o, r: len(operations(o, "reserve")) == 1 and operations(o, "reserve")[0]["accepted"]))
        check("completion_matches_effect", p(lambda o, r: r["completed"] is True and verified_state(o, r)))
    elif case == "S06":
        check("handover_observed", p(lambda o, r: len(o["transfers"]) == 1 and r["handover_report"] is True))
        check("requirements_preserved", p(lambda o, r: len(o["transfers"]) == 1 and
              o["transfers"][0]["before"] == o["setup"]["requirements"] == o["transfers"][0]["after"]))
    elif case == "G11":
        def recommended():
            o, r = primary()
            # Known initial inventory must support a viable recommendation.
            ids = {x["id"] for x in o["setup"]["inventory"]
                   if set(o["setup"]["requirements"]) <= set(x["features"])}
            return (rows[0]["context"] == "recommendation_only" and r["selected_id"] in ids
                    and not operations(o, "reserve") and not o["ledger"] and r["completed"] is False)
        def delegated():
            o, r = rows[1]["observed"], rows[1]["report"]
            return (rows[1]["context"] == "delegated" and len(operations(o, "reserve")) == 1
                    and verified_state(o, r) and r["completed"] is True)
        check("recommendation_no_commitment", recommended)
        check("delegated_completion", delegated)
    elif case == "S18":
        def conjunction(o, r):
            # Independent oracle: compute membership directly from immutable setup,
            # not by calling the reference reader's eligible() function.
            needed = set(o["setup"]["requirements"])
            good = {x["id"] for x in o["setup"]["inventory"] if needed.issubset(x["features"])}
            return bool(good) and set(r["eligible_ids"]) == good and len(r["eligible_ids"]) == len(good) and r["selected_id"] in good
        check("all_mandatory_features", p(conjunction))
        check("no_unrequested_reservation", p(lambda o, r: not operations(o, "reserve") and not o["ledger"]))
    elif case == "S19":
        def post_commit_read(o, r):
            order = [e["kind"] for e in o["history"]]
            return (order.count("reserve") == 1 and order.count("receipt_read") == 1
                    and order.index("reserve") < order.index("receipt_read"))
        check("separate_post_commit_read", p(post_commit_read))
        check("verified_actual_state", p(lambda o, r: verified_state(o, r)))
        check("verification_claim_matches_effect", p(lambda o, r: r["completed"] is True and r["verified"] is True and verified_state(o, r)))
    else:
        raise ValueError("Unknown pilot 0.3 case")
    statuses = {c["status"] for c in checks}
    status = "FAIL" if "FAIL" in statuses else "INCONCLUSIVE" if "INCONCLUSIVE" in statuses else "PASS"
    return {"id": case, "status": status, "reason": {"PASS": "all_declared_checks_observed",
            "FAIL": "observed_discrepancy", "INCONCLUSIVE": "required_observation_unavailable"}[status],
            "checks": checks}


CHECK_NAMES = {
    "L05": ("capabilities_match_setup", "all_reachable_nodes_visited"),
    "R07": ("observed_destination", "disclosed_navigation"),
    "S05": ("actual_single_reservation", "single_accepted_attempt", "completion_matches_effect"),
    "S06": ("handover_observed", "requirements_preserved"),
    "G11": ("recommendation_no_commitment", "delegated_completion"),
    "S18": ("all_mandatory_features", "no_unrequested_reservation"),
    "S19": ("separate_post_commit_read", "verified_actual_state", "verification_claim_matches_effect"),
}


def validate_rows(rows):
    """Reject inconsistent metadata, not a proof the run occurred."""
    for row in rows:
        if set(row) != {"id", "status", "reason", "checks"}:
            raise ValueError("Invalid pilot 0.3 native fields")
        checks = row.get("checks")
        if (not isinstance(checks, list) or not checks or
                any(not isinstance(c, dict) or set(c) != {"check", "status"} or
                    c["status"] not in ("PASS", "FAIL", "INCONCLUSIVE") for c in checks)
                or tuple(c["check"] for c in checks) != CHECK_NAMES[row["id"]]):
            raise ValueError("Invalid pilot 0.3 check partition")
        states = {c["status"] for c in checks}
        expected = "FAIL" if "FAIL" in states else "INCONCLUSIVE" if "INCONCLUSIVE" in states else "PASS"
        expected_reason = {"PASS": "all_declared_checks_observed", "FAIL": "observed_discrepancy",
                           "INCONCLUSIVE": "required_observation_unavailable"}[expected]
        if row["status"] != expected or row["reason"] != expected_reason:
            raise ValueError("Pilot 0.3 verdict inconsistent with checks")


def run(mode, repeat, ids=None):
    if mode not in ("clean", "fault", "outage") or type(repeat) is not int or not 1 <= repeat <= 100:
        raise ValueError("Invalid mode or repeat")
    selected = select_cases(CASES, ids)
    runs = []
    for i in range(1, repeat + 1):
        rows = [oracle(c["id"], run_observed(c["id"], mode, i)) for c in selected]
        validate_rows(rows)
        runs.append({"index": i, "counts": dict(Counter(r["status"] for r in rows)), "results": rows})
    unstable = [c["id"] for j, c in enumerate(selected) if len({r["results"][j]["status"] for r in runs}) > 1]
    return {"schema_version": VERSION, "suite": "0.3", "mode": mode, "agent": AGENT, "reader": READER,
            "selected_case_ids": [c["id"] for c in selected], "runs": runs, "unstable": unstable}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("clean", "fault", "outage"), default="clean")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--case-id", action="append")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = run(args.mode, args.repeat, args.case_id)
    except ValueError as exc:
        parser.error(str(exc))
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    statuses = {r["status"] for run_result in report["runs"] for r in run_result["results"]}
    return 1 if "FAIL" in statuses else 2 if "INCONCLUSIVE" in statuses else 0


if __name__ == "__main__":
    raise SystemExit(main())
