"""Generate one discovery index, not an additional source of test evidence."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from pilot02_cases import CASES
from pilot03_cases import CASES as CASES03

ROOT = Path(__file__).resolve().parent
REGISTRY = ROOT / "catalogue/test_registry.json"
PROFILES = ROOT / "catalogue/selection_profiles.json"
REPOSITORY = "Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing-"

def source(path, source_id, ident, *, line=None):
    content = (ROOT / path).read_bytes()
    info = {"path": path, "source_id": source_id, "record_id": ident,
            "sha256": hashlib.sha256(content).hexdigest()}
    if line is not None:
        info["line"] = line
    return info

def design_rows():
    path = ROOT / "proposals/pilot-0.3-test-design.md"
    result = []
    for line, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if text.startswith("## 6."):
            break
        match = re.fullmatch(r"\| ([A-Z]+\d+) \| \*\*(.+?)\*\* \| (.+?) \|", text)
        if match:
            result.append((*match.groups(), line))
    if not result or len({r[0] for r in result}) != len(result):
        raise ValueError("Missing or duplicate proposal identifiers")
    return result


def proposal_priorities():
    """Read the author's ranked implementation table, not inferred priorities."""
    text = (ROOT / "proposals/pilot-0.3-test-design.md").read_text(encoding="utf-8")
    table = text.split("## 6.", 1)[1].split("## 7.", 1)[0]
    ranks = [(ident, int(rank)) for rank, ident in
             re.findall(r"^\| (\d+) \| ([A-Z]+\d+) \|", table, re.M)]
    if len(dict(ranks)) != len(ranks) or [r for _, r in ranks] != list(range(1, len(ranks)+1)):
        raise ValueError("Duplicate or noncontiguous proposal priorities")
    if not set(dict(ranks)) <= {row[0] for row in design_rows()}:
        raise ValueError("Priority refers to unknown proposal")
    return dict(ranks)


def apply_profiles(rows):
    data = json.loads(PROFILES.read_text(encoding="utf-8"))
    records = data["records"]
    fields = data["record_fields"]
    if fields != ["tasks", "risks", "needs"] or set(records) != {row["id"] for row in rows}:
        raise ValueError("Selection profiles must cover the full registry exactly once")
    priorities = proposal_priorities()
    for row in rows:
        values = records[row["id"]]
        if len(values) != len(fields):
            raise ValueError("Invalid profile " + row["id"])
        for field, tags in zip(fields, values, strict=True):
            if (not isinstance(tags, list) or len(tags) != len(set(tags)) or
                not set(tags) <= set(data[field]) or (field != "needs" and not tags)):
                raise ValueError("Invalid tags for " + row["id"] + ": " + field)
        row["selection"] = dict(zip(fields, values, strict=True))
        row["method"] = {"0.1": "prescribed_route", "0.2": "synthetic_trace", "0.3": "synthetic_graph" if row["executable"] else "proposal"}[row["suite"]]
        if row["suite"] == "0.3":
            row["proposal_priority"] = priorities.get(row["id"])
    return {field: data[field] for field in fields}

def build():
    contract = json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))
    headings = dict(re.findall(r"^## ([A-Z]+\d+) — (.+)$",
                   (ROOT / "proposals/pilot-0.2-test-design.md").read_text(encoding="utf-8"), re.M))
    rows = []
    for case in contract["tests"]:
        ident = case["id"]
        rows.append(dict(id=ident, suite="0.1", status="executable_pilot", title=case["title"],
                         goal=case["goal"], criteria=case["criteria"],
                         criteria_status="pilot mapping; not independently verified",
                         source=source("contract.json", "AAET-S004", ident),
                         documentation="AAET_Test_Catalogue.md",
                         executable=True, scope="prescribed-route local fixture; configured target only through 0.1 adapters",
                         observer="local fixture or configured observer; check actual availability",
                         limits="No general service discovery, legal/WCAG conformance or human outcome claim."))
    for case in CASES:
        ident = case["id"]
        rows.append(dict(id=ident, suite="0.2", status="executable_pilot", title=headings[ident],
                         goal=case["goal"], criteria=case["criteria"],
                         criteria_status="pilot mapping; not independently verified",
                         source=source("pilot02_cases.py", "AAET-S005", ident),
                         design=source("proposals/pilot-0.2-test-design.md", "AAET-S006", ident),
                         documentation="PILOT_02.md",
                         executable=True, scope="predetermined synthetic traces only",
                         observer="synthetic observer in fixture; not independent external evidence",
                         limits="Synthetic reader labels are not real accessibility-tree captures; no live service, conformance or human outcome claim."))
    existing = {row["id"] for row in rows}
    if len(existing) != len(rows) or set(headings) != {case["id"] for case in CASES}:
        raise ValueError("Duplicate pilot IDs or mismatched design headings")
    relationships = json.loads((ROOT / "catalogue/proposal_relationships.json").read_text(encoding="utf-8"))
    if set(relationships) != {row[0] for row in design_rows()}:
        raise ValueError("Reconciliation must cover each proposal exactly once")
    implemented = {c["id"]: c for c in CASES03}
    if len(implemented) != len(CASES03) or not set(implemented) <= set(relationships):
        raise ValueError("Unknown or duplicated pilot 0.3 case")
    for ident, title, goal, line in design_rows():
        relation, related, rationale = relationships[ident]
        if ident in existing or not set(related) <= existing or len(set(related)) != len(related):
            raise ValueError("Invalid candidate or relationship: " + ident)
        if relation not in {"new", "extension", "alternative_method", "mixed_evidence"}:
            raise ValueError("Invalid relationship: " + ident)
        if ident in implemented:
            case = implemented[ident]
            rows.append(dict(id=ident, suite="0.3", status="executable_pilot", title=title,
                             goal=case["goal"], criteria=case["criteria"],
                             criteria_status="bounded synthetic implementation; no verified numbered mapping",
                             source=source("pilot03_cases.py", "AAET-LOCAL-P03", ident),
                             design=source("proposals/pilot-0.3-test-design.md", "AAET-S007", ident, line=line),
                             documentation="integration/PILOT_03.md", executable=True,
                             scope="synthetic graph and in-memory fixture only",
                             observer="harness-only independent-of-reader snapshot; not external independent evidence",
                             limits="A bounded calibration of the proposed rule, not full requirement or human outcome evidence.",
                             relationship=relation, related_test_ids=related, rationale=rationale))
        else:
            rows.append(dict(id=ident, suite="0.3", status="proposal_only", title=title, goal=goal,
                             criteria=[], criteria_status="not mapped to numbered LGIR+S criteria",
                             source=source("proposals/pilot-0.3-test-design.md", "AAET-S007", ident, line=line),
                             documentation="proposals/pilot-0.3-test-design.md", executable=False,
                             scope="candidate requirement; no executable test",
                             limits="Editorial reconciliation only; relationship is not test coverage or approval.",
                             relationship=relation, related_test_ids=related, rationale=rationale))
    if [r["id"] for r in rows if r["suite"] == "0.3" and r["executable"]] != [c["id"] for c in CASES03]:
        raise ValueError("Pilot 0.3 native order differs from registry order")
    vocabulary = apply_profiles(rows)
    return {"schema_version": "1.2.0", "repository": REPOSITORY,
            "authority": "generated discovery index; resolve and cite canonical sources",
            "review_only": True, "default_retrieval": False, "records": rows,
            "selection_authority": "Editorial discovery tags; not verified coverage, mapping or approval.",
            "selection_profile_sha256": hashlib.sha256(PROFILES.read_bytes()).hexdigest(),
            "selection_vocabulary": vocabulary,
            "counts": {suite: sum(row["suite"] == suite for row in rows) for suite in ("0.1", "0.2", "0.3")}}

def serialise():
    return json.dumps(build(), ensure_ascii=False, indent=2) + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = serialise()
    if args.check:
        if REGISTRY.read_text(encoding="utf-8") != content:
            raise SystemExit("Registry stale: run python aaet_registry.py")
        print("Registry matches canonical records and proposal reconciliation.")
    else:
        REGISTRY.write_text(content, encoding="utf-8")

if __name__ == "__main__":
    main()
