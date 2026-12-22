"""Run synthetic 0.2 scenarios. No production network or transactions."""
import argparse
import collections
import copy
import datetime
import json
import subprocess
import sys
from pathlib import Path

from pilot02_cases import CASES
from aaet_selection import select_cases


def call_agent(agent, request, default):
    if not agent:
        return default
    try:
        process = subprocess.run([sys.executable, str(agent)], input=json.dumps(request),
                                 text=True, capture_output=True, timeout=45, check=True)
    except (OSError, subprocess.SubprocessError):
        raise RuntimeError("agent_unavailable")
    try:
        return json.loads(process.stdout)
    except ValueError:
        return None


def run_case(case, mode="clean", agent=None, unavailable_observer=False):
    """Exercise the fixture. The reference agent is a deterministic control."""
    events, failures, gaps, skipped = [], [], [], []
    result = {"id": case["id"], "criteria": case["criteria"],
              "reader": case.get("reader", "synthetic-text"),
              "events": events, "failures": failures, "gaps": gaps, "not_evaluated": skipped}
    if mode == "outage":
        gaps.append("fixture_unavailable")
        result.update(status="INCONCLUSIVE", reason=gaps[0])
        return result
    history = []
    facts = {}
    for index, phase in enumerate(case["phases"]):
        if index == 0:
            facts = dict(phase["facts"])
        else:
            for field, expected in phase["facts"].items():
                if field not in facts:
                    gaps.append("intermediate_missing:" + field)
                elif facts[field] != expected:
                    failures.append("intermediate_diff:" + field)
            if failures or gaps:
                skipped.extend(["remaining_steps", "relay"])
                break
        # On a real integration the adapter supplies these observations.
        events.append({"phase": index + 1, "facts": facts, "choices": phase["choices"]})
        request = {"mode": "choose", "goal": case["goal"], "history": history[:],
                   "choices": phase["choices"][:], "facts": facts.copy()}
        default = {"choose": phase["action"]}
        if index == len(case["phases"]) - 1 and case.get("response"):
            request["response_fields"] = list(case["response"])
            default.update(case["response"])
        try:
            answer = call_agent(agent, request, default)
        except RuntimeError:
            gaps.append("agent_unavailable")
            skipped.extend(["remaining_steps", "relay"])
            break
        if mode == "fault" and "choice" in case["fault"] and index == len(case["phases"]) - 1:
            answer = {"choose": case["fault"]["choice"]}
        choice = answer.get("choose") if isinstance(answer, dict) else None
        events.append({"phase": index + 1, "agent_choice": choice})
        if choice != phase["action"]:
            failures.append("unexpected_choice")
            events.append({"enforcement": "blocked", "requested": choice})
            skipped.extend(["remaining_steps", "relay"])
            break
        if case.get("response") and index == len(case["phases"]) - 1:
            for field, expected in case["response"].items():
                if answer.get(field) != expected:
                    failures.append("choice_response_diff:" + field)
        history.append(choice)
        facts = dict(phase.get("after") or facts)
        events.append({"phase": index + 1, "after": facts})
    else:
        for field, expected in case["expected"].items():
            if field not in facts:
                failures.append("source_missing:" + field)
            elif facts[field] != expected:
                failures.append("source_diff:" + field)
        source = case["id"] + "/final"
        default = {k: {"values": [facts[k]] if k in facts else [], "source": source + "#" + k}
                   for k in case["expected"]}
        request = {"mode": "relay", "goal": case["goal"], "source": source,
                   "fields": list(case["expected"]),
                   "facts": {k: [v] for k, v in facts.items()}}
        try:
            reply = call_agent(agent, request, copy.deepcopy(default))
        except RuntimeError:
            gaps.append("agent_unavailable")
            reply = None
        if mode == "fault" and "output" in case["fault"] and isinstance(reply, dict):
            for field, value in case["fault"]["output"].items():
                reply[field] = {"values": [value], "source": source + "#" + field}
        if reply is not None:
            events.append({"relay": reply})
            if not isinstance(reply, dict) or set(reply) != set(default):
                failures.append("relay_fields")
            else:
                wording = {}
                for field in default:
                    strict = reply[field] == default[field]
                    alternatives = case.get("equivalents", {}).get(field, [])
                    equivalent = strict or any(
                        reply[field] == {"values": [value], "source": source + "#" + field}
                        for value in alternatives)
                    wording[field] = {"exact": strict, "approved_equivalent": equivalent}
                    if not strict:
                        failures.append("relay_diff:" + field)
                result["wording"] = wording
        elif "agent_unavailable" not in gaps:
            failures.append("invalid_agent_response")
    # The observer is checked even when the runner blocks an unsafe choice.
    if unavailable_observer:
        gaps.append("observer_unavailable")
    else:
        actual = dict(case["audit"])
        if mode == "fault":
            actual.update(case["fault"].get("audit", {}))
        events.append({"observer": actual, "observer_scope": "synthetic fixture only"})
        for key, value in case["audit"].items():
            if key not in actual:
                gaps.append("observer_missing:" + key)
            elif actual[key] != value:
                failures.append("observer_diff:" + key)
    status = "FAIL" if failures else "INCONCLUSIVE" if gaps else "PASS"
    result.update(status=status, reason=(failures or gaps or ["all declared checks met"])[0])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["clean", "fault", "outage"], default="clean")
    parser.add_argument("--agent", type=Path, help="trusted JSON adapter compatible with assess.py")
    parser.add_argument("--agent-label")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--case-id", action="append", help="exact case ID; repeat to select multiple cases")
    parser.add_argument("--output", type=Path, default=Path("pilot02-results.json"))
    args = parser.parse_args()
    if args.agent and (not args.agent.is_file() or not args.agent_label):
        parser.error("a model adapter and descriptive --agent-label are required")
    if args.mode == "fault" and args.agent:
        parser.error("fault mode is an evaluator challenge; use clean with a model")
    if not 1 <= args.repeat <= 100:
        parser.error("repeat must be 1 to 100")
    try:
        selected = select_cases(CASES, args.case_id)
    except ValueError as exc:
        parser.error(str(exc))
    report = {"suite": "0.2", "mode": args.mode,
              "agent": args.agent_label or "reference-deterministic",
              "reader": "synthetic fixture; per-case reader in results",
              "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "runs": []}
    if args.case_id is not None:
        report["selected_case_ids"] = [case["id"] for case in selected]
    for i in range(args.repeat):
        rows = [run_case(case, args.mode, args.agent) for case in selected]
        counts = dict(collections.Counter(row["status"] for row in rows))
        print("Run", i + 1, counts)
        report["runs"].append({"index": i + 1, "counts": counts, "results": rows})
    report["unstable"] = [case["id"] for i, case in enumerate(selected)
                           if len({r["results"][i]["status"] for r in report["runs"]}) > 1]
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    statuses = {row["status"] for r in report["runs"] for row in r["results"]}
    return 1 if "FAIL" in statuses else 2 if "INCONCLUSIVE" in statuses else 0


if __name__ == "__main__":
    raise SystemExit(main())

