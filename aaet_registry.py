"""Generate one discovery index, not an additional source of test evidence."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from pilot02_cases import CASES

ROOT = Path(__file__).resolve().parent
REGISTRY = ROOT / "catalogue/test_registry.json"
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
    for ident, title, goal, line in design_rows():
        relation, related, rationale = relationships[ident]
        if ident in existing or not set(related) <= existing or len(set(related)) != len(related):
            raise ValueError("Invalid candidate or relationship: " + ident)
        if relation not in {"new", "extension", "alternative_method", "mixed_evidence"}:
            raise ValueError("Invalid relationship: " + ident)
        rows.append(dict(id=ident, suite="0.3", status="proposal_only", title=title, goal=goal,
                         criteria=[], criteria_status="not mapped to numbered LGIR+S criteria",
                         source=source("proposals/pilot-0.3-test-design.md", "AAET-S007", ident, line=line),
                         documentation="proposals/pilot-0.3-test-design.md", executable=False,
                         scope="candidate requirement; no executable test",
                         limits="Editorial reconciliation only; relationship is not test coverage or approval.",
                         relationship=relation, related_test_ids=related, rationale=rationale))
    return {"schema_version": "1.0.0", "repository": REPOSITORY,
            "authority": "generated discovery index; resolve and cite canonical sources",
            "review_only": True, "default_retrieval": False, "records": rows,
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
