"""Unified AAET discovery and local synthetic calibration entry point."""
import argparse
import collections
import datetime
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from aaet_registry import ROOT, REGISTRY, serialise
from aaet_selection import discover, plan, select_cases

RUNNERS = {"0.1": "assess.py", "0.2": "pilot02.py", "0.3": "pilot03.py"}
VERDICTS = {"PASS", "FAIL", "INCONCLUSIVE"}

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def checked_registry():
    if REGISTRY.read_text(encoding="utf-8") != serialise():
        raise ValueError("Registry is stale; run python aaet_registry.py")
    return json.loads(REGISTRY.read_text(encoding="utf-8"))

def validate_native(report, suite, mode, repeat, ids):
    if not isinstance(report, dict):
        raise ValueError("Native report must be an object")
    if report.get("suite") != suite or report.get("mode") != mode:
        raise ValueError("Wrong report suite or mode")
    if report.get("agent") != {"0.1": "reference-extractive-0.1",
                               "0.2": "reference-deterministic", "0.3": "reference-graph-reader-0.3"}[suite]:
        raise ValueError("Not a reference calibration report")
    if suite == "0.3":
        from pilot03 import VERSION, READER
        if report.get("schema_version") != VERSION or report.get("reader") != READER or report.get("selected_case_ids") != ids:
            raise ValueError("Wrong pilot 0.3 reference metadata")
    if "selected_case_ids" in report and report["selected_case_ids"] != ids:
        raise ValueError("Native selected-case IDs disagree with requested scope")
    runs = report.get("runs")
    if not isinstance(runs, list) or len(runs) != repeat:
        raise ValueError("Wrong repeat count")
    statuses = set()
    for index, run in enumerate(runs, 1):
        rows = run["results"]
        if run["index"] != index or [r["id"] for r in rows] != ids:
            raise ValueError("Missing, duplicated, extra or out-of-order test IDs")
        if any(r["status"] not in VERDICTS or not r.get("reason") for r in rows):
            raise ValueError("Invalid case verdict or missing reason")
        if suite == "0.3":
            from pilot03 import validate_rows
            validate_rows(rows)
        counts = collections.Counter(r["status"] for r in rows)
        if dict(counts) != run["counts"]:
            raise ValueError("Report counts disagree with result records")
        statuses.update(counts)
    unstable = [ident for j, ident in enumerate(ids)
                if len({r["results"][j]["status"] for r in runs}) > 1]
    if report.get("unstable") != unstable:
        raise ValueError("Unstable cases disagree with native runs")
    return verdict(statuses)

def verdict(statuses):
    return 1 if "FAIL" in statuses else 2 if "INCONCLUSIVE" in statuses else 0

def run_local(suites, mode, repeat, case_ids=None):
    registry = checked_registry()
    from aaet_definition_manifest import checked_definitions, DEFINITIONS
    definitions = checked_definitions()
    if not suites or len(set(suites)) != len(suites) or not set(suites) <= set(RUNNERS):
        raise ValueError("Select supported, unique executable suites")
    if mode not in ("clean", "fault", "outage") or type(repeat) is not int or not 1 <= repeat <= 100:
        raise ValueError("Invalid calibration mode or repeat count")
    executable = [r for r in registry["records"] if r["executable"] and r["suite"] in suites]
    selected = select_cases(executable, case_ids)
    selected_ids = {r["id"] for r in selected}
    report = {"schema_version": "1.2.0", "scope": "synthetic calibration only",
              "mode": mode, "repeat": repeat, "registry_sha256": file_hash(REGISTRY),
              "definition_manifest_sha256": file_hash(DEFINITIONS),
              "wrapper_sha256": file_hash(ROOT / "aaet.py"),
              "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "limits": "Reference controls only; no live service, model, WCAG conformance, legal compliance or human outcome.",
              "suites": [], "selected_case_ids": [r["id"] for r in selected]}
    codes = []
    with tempfile.TemporaryDirectory(prefix="aaet-") as temp:
        for suite, script in RUNNERS.items():
            all_ids = [r["id"] for r in registry["records"] if r["suite"] == suite and r["executable"]]
            ids = [ident for ident in all_ids if ident in selected_ids]
            excluded = [ident for ident in all_ids if ident not in selected_ids]
            item = {"suite": suite, "runner": script, "runner_sha256": file_hash(ROOT / script),
                    "case_ids": all_ids, "selected_case_ids": ids, "not_selected_case_ids": excluded,
                    "dependency_sha256": definitions["dependencies"][suite]}
            report["suites"].append(item)
            if not ids:
                item.update(execution="not_selected", not_evaluated=all_ids)
                continue
            dest = Path(temp) / (suite + ".json")
            try:
                command = [sys.executable, str(ROOT / script), "--mode", mode,
                           "--repeat", str(repeat), "--output", str(dest)]
                if case_ids is not None:
                    for ident in ids:
                        command.extend(["--case-id", ident])
                process = subprocess.run(command,
                                         cwd=ROOT, capture_output=True, text=True, timeout=180 * repeat)
                native = json.loads(dest.read_text(encoding="utf-8"))
                code = validate_native(native, suite, mode, repeat, ids)
                if case_ids is not None and native.get("selected_case_ids") != ids:
                    raise ValueError("Native report omitted explicit selection")
                if process.returncode != code:
                    raise ValueError("Native exit code disagrees with reported results")
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
                item.update(execution="unavailable", reason=type(exc).__name__,
                            not_evaluated=all_ids)
                codes.append(2)
            else:
                # Preserve native evidence and semantics, not just the headline verdict.
                item.update(execution="reported", native_exit_code=code, native_report=native,
                            not_evaluated=excluded)
                codes.append(code)
    report["proposal_ids_not_executable"] = [r["id"] for r in registry["records"] if not r["executable"]]
    report["exit_code"] = 1 if 1 in codes else 2 if 2 in codes else 0
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    cat = sub.add_parser("catalogue", help="Discover records without running tests")
    planner = sub.add_parser("plan", help="Draft a selection for human review; never runs tests")
    for command in (cat, planner):
        command.add_argument("--id", action="append", help="exact ID, repeatable")
        command.add_argument("--suite", choices=["all", "0.1", "0.2", "0.3"], default="all")
        command.add_argument("--status", choices=["executable_pilot", "proposal_only"])
        command.add_argument("--task", action="append", default=[])
        command.add_argument("--risk", action="append", default=[])
        command.add_argument("--need", action="append", default=[])
        command.add_argument("--criterion", action="append", default=[])
        command.add_argument("--query", help="literal title and goal word filter")
    detail = sub.add_parser("definition", help="Read exact definition metadata and source locator")
    detail.add_argument("--id", required=True)
    run = sub.add_parser("run", help="Run deterministic synthetic controls only")
    run.add_argument("--suite", choices=["all", *RUNNERS], default="all")
    run.add_argument("--mode", choices=["clean", "fault", "outage"], default="clean")
    run.add_argument("--repeat", type=int, default=1)
    run.add_argument("--id", action="append", help="exact executable case ID; repeatable")
    run.add_argument("--output", type=Path, required=True)
    sub.add_parser("verify", help="Run all three pilot checkers and bridge checks")
    args = parser.parse_args()
    if args.command in ("catalogue", "plan"):
        registry = checked_registry()
        filters = dict(ids=[ident.upper() for ident in args.id] if args.id else None,
                       suite=args.suite, status=args.status, tasks=args.task, risks=args.risk,
                       needs=args.need, criteria=args.criterion, query=args.query)
        try:
            if args.command == "plan":
                result = plan(registry, **filters)
            else:
                rows = discover(registry, **filters)
                result = dict(registry, records=rows, matched_count=len(rows),
                              match_status="matched" if rows else "no_match_not_coverage")
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.command == "definition":
        from aaet_definition_manifest import checked_definitions
        data = checked_definitions()
        rows = [row for row in data["definitions"] if row["id"] == args.id.upper()]
        if not rows:
            parser.error("unknown or non-executable test ID; use catalogue for proposals")
        print(json.dumps(rows[0], ensure_ascii=False, indent=2))
        return 0
    if args.command == "verify":
        checked_registry()
        from aaet_definition_manifest import checked_definitions
        checked_definitions()
        for script in ("verify.py", "bridges_check.py", "verify_pilot02.py", "verify_pilot03.py"):
            if subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT).returncode:
                return 1
        return 0
    if not 1 <= args.repeat <= 100:
        parser.error("repeat must be 1 to 100")
    if args.output.exists():
        parser.error("output already exists; choose a new report path")
    # Exclusive create prevents overwriting a report even if another process races us.
    try:
        report = run_local(list(RUNNERS) if args.suite == "all" else [args.suite],
                           args.mode, args.repeat, [ident.upper() for ident in args.id] if args.id else None)
    except ValueError as exc:
        parser.error(str(exc))
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    return report["exit_code"]

if __name__ == "__main__":
    raise SystemExit(main())
