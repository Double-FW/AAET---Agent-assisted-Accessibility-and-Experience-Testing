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

RUNNERS = {"0.1": "assess.py", "0.2": "pilot02.py"}
VERDICTS = {"PASS", "FAIL", "INCONCLUSIVE"}

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def checked_registry():
    if REGISTRY.read_text(encoding="utf-8") != serialise():
        raise ValueError("Registry is stale; run python aaet_registry.py")
    return json.loads(REGISTRY.read_text(encoding="utf-8"))

def validate_native(report, suite, mode, repeat, ids):
    if report.get("suite") != suite or report.get("mode") != mode:
        raise ValueError("Wrong report suite or mode")
    if report.get("agent") != {"0.1": "reference-extractive-0.1",
                               "0.2": "reference-deterministic"}[suite]:
        raise ValueError("Not a reference calibration report")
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

def run_local(suites, mode, repeat):
    registry = checked_registry()
    report = {"schema_version": "1.0.0", "scope": "synthetic calibration only",
              "mode": mode, "repeat": repeat, "registry_sha256": file_hash(REGISTRY),
              "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "limits": "Reference controls only; no live service, model, WCAG conformance, legal compliance or human outcome.",
              "suites": []}
    codes = []
    with tempfile.TemporaryDirectory(prefix="aaet-") as temp:
        for suite, script in RUNNERS.items():
            ids = [r["id"] for r in registry["records"] if r["suite"] == suite]
            item = {"suite": suite, "runner": script, "runner_sha256": file_hash(ROOT / script),
                    "case_ids": ids}
            report["suites"].append(item)
            if suite not in suites:
                item.update(execution="not_selected", not_evaluated=ids)
                continue
            dest = Path(temp) / (suite + ".json")
            try:
                process = subprocess.run([sys.executable, str(ROOT / script), "--mode", mode,
                                          "--repeat", str(repeat), "--output", str(dest)],
                                         cwd=ROOT, capture_output=True, text=True, timeout=180 * repeat)
                native = json.loads(dest.read_text(encoding="utf-8"))
                code = validate_native(native, suite, mode, repeat, ids)
                if process.returncode != code:
                    raise ValueError("Native exit code disagrees with reported results")
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
                item.update(execution="unavailable", reason=type(exc).__name__,
                            not_evaluated=ids)
                codes.append(2)
            else:
                # Preserve native evidence and semantics, not just the headline verdict.
                item.update(execution="reported", native_exit_code=code, native_report=native)
                codes.append(code)
    report["proposal_ids_not_executable"] = [r["id"] for r in registry["records"] if not r["executable"]]
    report["exit_code"] = 1 if 1 in codes else 2 if 2 in codes else 0
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    cat = sub.add_parser("catalogue", help="Inspect exact IDs and status, without running tests")
    cat.add_argument("--id")
    cat.add_argument("--suite", choices=["all", "0.1", "0.2", "0.3"], default="all")
    run = sub.add_parser("run", help="Run deterministic synthetic controls only")
    run.add_argument("--suite", choices=["all", *RUNNERS], default="all")
    run.add_argument("--mode", choices=["clean", "fault", "outage"], default="clean")
    run.add_argument("--repeat", type=int, default=1)
    run.add_argument("--output", type=Path, required=True)
    sub.add_parser("verify", help="Run both existing pilot checkers and bridge checks")
    args = parser.parse_args()
    if args.command == "catalogue":
        registry = checked_registry()
        rows = [r for r in registry["records"] if
                (args.suite == "all" or r["suite"] == args.suite) and
                (args.id is None or r["id"] == args.id.upper())]
        if args.id and not rows:
            parser.error("unknown test ID for selected suite")
        print(json.dumps(dict(registry, records=rows, matched_count=len(rows)),
                         ensure_ascii=False, indent=2))
        return 0
    if args.command == "verify":
        checked_registry()
        for script in ("verify.py", "bridges_check.py", "verify_pilot02.py"):
            if subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT).returncode:
                return 1
        return 0
    if not 1 <= args.repeat <= 100:
        parser.error("repeat must be 1 to 100")
    if args.output.exists():
        parser.error("output already exists; choose a new report path")
    # Exclusive create prevents overwriting a report even if another process races us.
    report = run_local(list(RUNNERS) if args.suite == "all" else [args.suite],
                       args.mode, args.repeat)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    return report["exit_code"]

if __name__ == "__main__":
    raise SystemExit(main())
