"""Local report inspection and test-management review; no execution or MCP transport."""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

import aaet
from aaet_definition_manifest import DEFINITIONS, checked_definitions

ROOT = aaet.ROOT
EXPECTED = {"clean": "PASS", "fault": "FAIL", "outage": "INCONCLUSIVE"}
LIMIT = "Synthetic reference controls only; not a product, model, participant or conformance assessment."
MAX_BYTES = 32 * 1024 * 1024
FORMATS = FormatChecker()


def parse_time(value):
    # Require a timezone and full time even when optional jsonschema format extras
    # are absent. Python datetime does not support leap seconds.
    if not isinstance(value, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2}"
            r"(?:\.[0-9]+)?(?:[Zz]|[+-][0-9]{2}:[0-9]{2})", value):
        raise ValueError("Invalid timezone-bearing date-time")
    return datetime.datetime.fromisoformat(value.replace("Z", "+00:00").replace("z", "+00:00"))


@FORMATS.checks("date-time", raises=ValueError)
def check_time(value):
    if not isinstance(value, str):
        return True  # Type is handled by the schema.
    parse_time(value)
    return True


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


def invalid_constant(_):
    raise ValueError("Non-finite JSON number")


def read_json(path):
    # Only caller-approved local files. No fetched URLs, no report-store lookup.
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "Input exceeds local review size limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=invalid_constant), hashlib.sha256(raw).hexdigest()


def validate_schema(name, data):
    schema = json.loads((ROOT / "schemas" / (name + ".schema.json")).read_text(encoding="utf-8"))
    # Do not echo rejected instance contents (which can contain private evidence).
    require(Draft202012Validator(schema, format_checker=FORMATS).is_valid(data),
            "Input does not satisfy the " + name + " contract")


def check_hash(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value),
            "Invalid source digest")


def native_metadata(native, suite, ids, all_ids):
    """Check local reference configuration, allowing no custom model/target."""
    require("agent_adapter_sha256" not in native, "External model is not a calibration")
    if ids != all_ids:
        require(native.get("selected_case_ids") == ids, "Native selection missing")
    if suite == "0.1":
        from assess import digest
        contract = json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))
        require(native.get("contract_sha256") == digest(contract)
                and native.get("build") == contract["build"]
                and native.get("adapter") == "http"
                and "browser" not in native, "Reference contract or configuration differs")
        if "selected_case_ids" in native:
            expected = digest(dict(contract, tests=[r for r in contract["tests"] if r["id"] in ids]))
            require(native.get("selected_contract_sha256") == expected, "Selected contract differs")
        else:
            require("selected_contract_sha256" not in native, "Unexpected selected contract")
        # Versions are self-reported; restrict the values copied to metadata.
        for field in ("python", "lxml"):
            require(isinstance(native.get(field), str)
                    and re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}", native[field]),
                    "Missing or invalid runtime version")
        return {"python": native["python"], "lxml": native["lxml"]}
    if suite == "0.3":
        from pilot03 import VERSION, READER
        require(native.get("reader") == READER and native.get("schema_version") == VERSION
                and native.get("selected_case_ids") == ids, "Unexpected pilot 0.3 reader or selection")
        return {}
    require(native.get("reader") == "synthetic fixture; per-case reader in results",
            "Unexpected pilot 0.2 reader")
    # Native pilot 0.2 does not record runtime versions.
    return {}


def inspect(report, source_sha256):
    """Validate against the current trusted checkout and project safe review metadata.

    source_sha256 must be computed by the caller over the exact input bytes.
    Matching hashes and internally consistent records do not authenticate a run.
    """
    check_hash(source_sha256)
    validate_schema("calibration-report", report)
    require(type(report["repeat"]) is int and type(report["exit_code"]) is int,
            "Invalid report numeric fields")
    registry, definitions = aaet.checked_registry(), checked_definitions()
    hashes = {"registry_sha256": aaet.file_hash(aaet.REGISTRY),
              "definition_manifest_sha256": aaet.file_hash(DEFINITIONS),
              "wrapper_sha256": aaet.file_hash(ROOT / "aaet.py")}
    require(all(report[key] == value for key, value in hashes.items()),
            "Report does not match this checkout; use its trusted pinned version")
    executable = [r for r in registry["records"] if r["executable"]]
    proposals = [r["id"] for r in registry["records"] if not r["executable"]]
    selected = report["selected_case_ids"]
    require(selected == [r["id"] for r in executable if r["id"] in selected]
            and report["proposal_ids_not_executable"] == proposals, "Report registry scope differs")
    require([s["suite"] for s in report["suites"]] == list(aaet.RUNNERS), "Report suite order differs")
    expected = EXPECTED[report["mode"]]
    rows, codes, runtime = [], [], {}
    for index, item in enumerate(report["suites"]):
        suite = item["suite"]
        script = aaet.RUNNERS[suite]
        ids = [r["id"] for r in executable if r["suite"] == suite]
        chosen = [i for i in ids if i in selected]
        excluded = [i for i in ids if i not in selected]
        require(item["runner"] == script and item["runner_sha256"] == aaet.file_hash(ROOT / script)
                and item["dependency_sha256"] == definitions["dependencies"][suite],
                "Report runner or dependency hashes differ")
        require((item["case_ids"], item["selected_case_ids"], item["not_selected_case_ids"]) ==
                (ids, chosen, excluded), "Report case partition differs")
        execution = item["execution"]
        require((not chosen) == (execution == "not_selected"), "Report execution scope differs")
        require(item["not_evaluated"] == (excluded if execution == "reported" else ids),
                "Report missing-evidence partition differs")
        if execution == "reported":
            native = item["native_report"]
            runtime[suite] = native_metadata(native, suite, chosen, ids)
            try:
                code = aaet.validate_native(native, suite, report["mode"], report["repeat"], chosen)
                for run in native["runs"]:
                    require(type(run["index"]) is int
                            and all(type(n) is int for n in run["counts"].values())
                            and all(isinstance(r["reason"], str) and r["reason"].strip()
                                    for r in run["results"]), "Invalid native result types")
            except (KeyError, IndexError, TypeError, AttributeError, ValueError):
                raise ValueError("Invalid native result structure or verdicts") from None
            require(type(item["native_exit_code"]) is int and code == item["native_exit_code"],
                    "Native exit code differs")
            codes.append(code)
        elif execution == "unavailable":
            codes.append(2)
        for ident in ids:
            row = {"id": ident, "suite": suite, "state": "not_selected", "observations": []}
            if ident in chosen:
                row["state"] = "runner_unavailable"
                if execution == "reported":
                    j = chosen.index(ident)
                    row["observations"] = [
                        {"repeat": k + 1, "verdict": run["results"][j]["status"],
                         "pointer": f"/suites/{index}/native_report/runs/{k}/results/{j}"}
                        for k, run in enumerate(native["runs"])]
                    verdicts = {o["verdict"] for o in row["observations"]}
                    row["state"] = ("unstable" if len(verdicts) > 1 else
                                    "as_expected" if verdicts == {expected} else "unexpected")
            rows.append(row)
    require(report["exit_code"] == (1 if 1 in codes else 2 if 2 in codes else 0),
            "Combined exit code differs")
    return {"schema_version": "1.0.0", "scope": "synthetic_calibration_review",
            "source_report_sha256": source_sha256, **hashes,
            "provenance": "matches_checkout_not_authenticated", "mode": report["mode"],
            "repeat": report["repeat"], "expected_control_verdict": expected,
            "runtime_metadata": runtime, "native_exit_code": report["exit_code"],
            "selected_case_ids": selected, "cases": rows, "proposal_ids_not_executable": proposals,
            "review_required_ids": [r["id"] for r in rows
                                    if r["state"] not in ("as_expected", "not_selected")],
            "limits": LIMIT}


def compare(baseline, current):
    """Compare reviewed controls, not product builds or accessibility scores."""
    fields = ("registry_sha256", "definition_manifest_sha256", "wrapper_sha256",
              "mode", "repeat", "selected_case_ids")
    differences = [key for key in fields if baseline[key] != current[key]]
    # A missing runner remains missing evidence, not a configuration mismatch.
    for suite in baseline["runtime_metadata"].keys() & current["runtime_metadata"].keys():
        if baseline["runtime_metadata"][suite] != current["runtime_metadata"][suite]:
            differences.append("runtime_metadata:" + suite)
    same = baseline["source_report_sha256"] == current["source_report_sha256"]
    if same:
        differences.append("same_report")
    before = {r["id"]: r for r in baseline["cases"]}
    rows = []
    for row in current["cases"]:
        a = before.get(row["id"], {}).get("state", "not_selected")
        b = row["state"]
        if differences:
            change = "incomparable"
        elif a == b == "not_selected":
            change = "not_selected"
        elif {a, b} & {"runner_unavailable", "not_selected"}:
            change = "missing_evidence"
        elif {a, b} & {"unstable"}:
            change = "unstable_review"
        elif a == b == "as_expected":
            change = "unchanged_expected"
        elif a == "as_expected":
            change = "new_discrepancy"
        elif b == "as_expected":
            change = "cleared_discrepancy"
        else:
            change = "persistent_discrepancy"
        rows.append({"id": row["id"], "baseline_state": a, "current_state": b, "change": change})
    return {"schema_version": "1.0.0", "scope": "synthetic_calibration_comparison",
            "baseline_report_sha256": baseline["source_report_sha256"],
            "current_report_sha256": current["source_report_sha256"],
            "comparison": "incomparable" if differences else "same_declared_configuration",
            "differences": sorted(differences), "cases": rows,
            "proposal_ids_not_executable": current["proposal_ids_not_executable"],
            "limits": LIMIT + " Pilot 0.2 and 0.3 runtime versions are not recorded; run origin is unverified."}


def retest_plan(review):
    ids = review["review_required_ids"]
    return {"schema_version": "1.0.0", "scope": "draft_synthetic_retest",
            "source_report_sha256": review["source_report_sha256"],
            "registry_sha256": review["registry_sha256"],
            "definition_manifest_sha256": review["definition_manifest_sha256"],
            "wrapper_sha256": review["wrapper_sha256"],
            "mode": review["mode"], "repeat": review["repeat"], "case_ids": ids,
            "status": "review_required" if ids else "no_discrepancy_in_selected_controls",
            "not_selected_case_ids": [r["id"] for r in review["cases"] if r["state"] == "not_selected"],
            "proposal_ids_not_executable": review["proposal_ids_not_executable"],
            "limits": LIMIT + " Draft only; not an instruction to execute or a product regression plan."}


def index(records, name):
    result = {r["id"]: r for r in records}
    require(len(result) == len(records), "Duplicate " + name + " ID")
    return result


def review_management(record, source_sha256):
    """Validate a human-owned product assessment record, without verifying evidence."""
    check_hash(source_sha256)
    validate_schema("assessment-record", record)
    evidence = index(record["evidence"], "evidence")
    assessments = index(record["assessments"], "assessment")
    findings = index(record["findings"], "finding")
    defects = index(record["defects"], "defect")
    for item in evidence.values():
        if item["scope"] == "product":
            require(item["target_version"] == record["target_version"], "Product evidence target differs")
        require((item["method"] == "synthetic_calibration") == (item["scope"] == "synthetic"),
                "Evidence method and scope differ")
    for item in assessments.values():
        refs = item["evidence_ids"]
        require(set(refs) <= evidence.keys(), "Unknown assessment evidence")
        product = [evidence[i] for i in refs if evidence[i]["scope"] == "product"]
        require(all(e["context_ref"] == item["context_ref"] for e in product),
                "Product evidence context differs")
        if item["result"] in ("pass", "fail"):
            independent = [e for e in product if e["independent"]]
            require(bool(independent), "Pass/fail needs independent product evidence")
            if item["measurement"] == "human_outcome":
                require(any(e["method"] in ("participant_qualitative", "participant_quantitative")
                            for e in independent), "Human outcome needs participant evidence")
        if item["result"] in ("not_evaluated", "not_applicable"):
            require(not item.get("retest_of"), "Unassessed result cannot clear a failure")
    superseded = set()
    for item in assessments.values():
        prior = item.get("retest_of")
        if prior:
            require(prior in assessments and prior != item["id"], "Unknown or self retest")
            old = assessments[prior]
            require(item["result"] == "pass" and old["result"] == "fail"
                    and item["requirement_ref"] == old["requirement_ref"]
                    and item["context_ref"] == old["context_ref"]
                    and item["measurement"] == old["measurement"]
                    and not old.get("retest_of") and prior not in superseded,
                    "Retest must address the same failed requirement and context")
            old_product = [evidence[i] for i in old["evidence_ids"] if evidence[i]["scope"] == "product"]
            # Schema requires a timezone-bearing date-time. Compare times, not strings.
            def timestamp(e):
                return parse_time(e["observed_at"])
            old_sources = {e["source_ref"] for e in old_product}
            latest_old = max(timestamp(e) for e in old_product)
            require(any(i not in old["evidence_ids"] and evidence[i]["scope"] == "product"
                        and evidence[i]["independent"] and evidence[i]["source_ref"] not in old_sources
                        and timestamp(evidence[i]) > latest_old
                        and (item["measurement"] != "human_outcome" or evidence[i]["method"] in
                             ("participant_qualitative", "participant_quantitative"))
                        for i in item["evidence_ids"]),
                    "Retest requires new, later independent product evidence")
            superseded.add(prior)
    for item in findings.values():
        require(set(item["assessment_ids"]) <= assessments.keys(), "Unknown finding assessment")
        if item["impact"] == "observed":
            sources = [evidence[i] for a in item["assessment_ids"]
                       for i in assessments[a]["evidence_ids"]
                       if evidence[i]["scope"] == "product" and evidence[i]["independent"]]
            require(bool(sources), "Observed impact requires independent product evidence")
            if item["impact_domain"] == "human_outcome":
                require(any(e["method"] in ("participant_qualitative", "participant_quantitative")
                            for e in sources), "Observed human outcome needs participant evidence")
    for item in defects.values():
        require(set(item["finding_ids"]) <= findings.keys(), "Unknown defect finding")
        failed = {a for f in item["finding_ids"] for a in findings[f]["assessment_ids"]
                  if assessments[a]["result"] == "fail"}
        require(bool(failed), "Confirmed defect requires a failed product assessment")
        if item["state"] == "closed_verified":
            ids = item["retest_assessment_ids"]
            require(set(ids) <= assessments.keys()
                    and {assessments[a].get("retest_of") for a in ids} == failed
                    and all(assessments[a]["result"] == "pass" for a in ids),
                    "Closed defect requires a passing retest for every linked failure")
        else:
            require(not item["retest_assessment_ids"], "Retests for closure require verified-closed state")
    linked_findings = {f for d in defects.values() for f in d["finding_ids"]}
    require(all((f in linked_findings) == (item["disposition"] == "linked_defect")
                for f, item in findings.items()), "Finding disposition and defect links differ")
    # Human-owned review: no automatic acceptance, even if the ledger has no gaps.
    unresolved_assessments = sorted(a for a, item in assessments.items() if a not in superseded
                                     and item["result"] in ("fail", "inconclusive", "not_evaluated"))
    open_defects = sorted(d for d, item in defects.items() if item["state"] != "closed_verified")
    open_findings = sorted(f for f, item in findings.items() if item["disposition"] == "open")
    decision = record["decision"]
    exceptions = {(x["kind"], x["id"]) for x in decision["exceptions"]}
    require(len(exceptions) == len(decision["exceptions"]), "Duplicate release exception")
    gaps = ({("assessment", a) for a in unresolved_assessments}
            | {("defect", d) for d in open_defects} | {("finding", f) for f in open_findings})
    if decision["state"] in ("approved", "approved_with_exceptions"):
        require(all(parse_time(e["observed_at"]) <= parse_time(decision["recorded_at"])
                    for e in evidence.values()), "Decision predates recorded evidence")
        require(any(a["result"] == "pass" for a in assessments.values()), "No positive product evidence")
        if decision["state"] == "approved":
            require(not gaps and not exceptions, "Unresolved results or defects prevent unqualified approval")
        else:
            require(bool(gaps) and exceptions == gaps, "Exceptions must explicitly cover every open item")
    else:
        require(not exceptions, "Exceptions belong to an explicit approval with exceptions")
    return {"schema_version": "1.0.0", "scope": "assessment_record_review",
            "source_record_sha256": source_sha256, "validation": "structure_and_references_only",
            "unresolved_assessment_ids": unresolved_assessments, "open_defect_ids": open_defects,
            "open_finding_ids": open_findings,
            "superseded_failed_assessment_ids": sorted(superseded),
            "recorded_decision": decision["state"], "human_review_required": True,
            "limits": "Evidence content, scope completeness, permissions, reviewer authority and conformance are not verified."}


def inspect_file(path):
    return inspect(*read_json(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("inspect", "retest-plan", "management-review"):
        sub.add_parser(action).add_argument("input", type=Path)
    comparison = sub.add_parser("compare")
    comparison.add_argument("baseline", type=Path)
    comparison.add_argument("current", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "management-review":
            output = review_management(*read_json(args.input))
        elif args.action == "compare":
            output = compare(inspect_file(args.baseline), inspect_file(args.current))
        else:
            output = inspect_file(args.input)
            if args.action == "retest-plan":
                output = retest_plan(output)
    except (ValueError, OSError, KeyError, TypeError, AttributeError, RecursionError):
        # Never emit native values, private narrative or input paths on failure.
        print("Review rejected: invalid, unavailable or mismatched local record; inspect securely.", file=sys.stderr)
        return 2
    print(json.dumps(output, ensure_ascii=False, indent=2))
    # Successful review is not a successful test or approval.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
