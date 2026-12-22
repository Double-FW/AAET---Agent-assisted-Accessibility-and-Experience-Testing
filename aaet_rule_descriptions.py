"""Render/check the human-readable AAET catalogue from reviewed editorial metadata.

Consumes metadata only, never native answer keys, fixture values, observations
or reports. A changed source digest requires explicit editorial review.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, quote

ROOT = Path(__file__).resolve().parent
OUTPUT = "AAET_Rule_Descriptions.md"
EDITORIAL = "catalogue/rule_descriptions_editorial.json"
SOURCES = (
    "catalogue/test_registry.json",
    "catalogue/test_definition_manifest.json",
    "catalogue/requirements_mapping.json",
    "integration/operation_manifest.json",
)
PILOTS = (
    ("0.1", "Prescribed-route tests", "These checks use declared routes in the fictional Quay Arts service or an explicitly configured authorised target. They test only the prescribed conditions; they are not a general service assessment."),
    ("0.2", "Synthetic-trace tests", "These checks exercise agent responses to predetermined fictional traces, including an optional configured model. Reader and observer labels are synthetic, not real accessibility-tree or participant captures."),
    ("0.3", "Graph and state tests", "These bounded local checks use an in-memory service graph and independently recorded synthetic state. They do not establish outcomes for real services, models or people."),
)
PRINCIPLES = {"L": "Legible", "G": "Governable", "I": "Interpretable", "R": "Robust", "S": "Satisfactory"}
CLASSES = (
    ("catalogue_review", "Catalogue discovery and selection", "Authorised catalogue review"),
    ("federated_review", "Cross-repository guidance and evidence retrieval", "Authorised federated review"),
    ("calibration_review", "Calibration review and regression management", "Authorised calibration review"),
    ("private_assessment_review", "Private assessment-record review", "Authorised private assessment review"),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def sha(root, path):
    return hashlib.sha256((root / path).read_bytes()).hexdigest()


def index(rows, key):
    result = {}
    for row in rows:
        require(row[key] not in result, "Duplicate record: " + row[key])
        result[row[key]] = row
    return result


def slug(heading):
    # All linked headings use normal GitHub Markdown heading anchors.
    return re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")


def headings(text):
    return re.findall(r"^#{1,6} +(.+?) *$", text, flags=re.M)


def link(label, path, anchor=None):
    return "[" + label + "](" + quote(path, safe="/._-") + ("#" + anchor if anchor else "") + ")"


def section_link(label):
    return "- " + link(label, "", slug(label))


def check_doc_id(root, path, record_id):
    text = (root / path).read_text(encoding="utf-8")
    require(re.search(r"(?<![A-Za-z0-9])" + re.escape(record_id) + r"(?![A-Za-z0-9])", text),
            f"{record_id} not found in {path}")
    return text


def rule_link(root, row):
    rid = row["id"]
    path = row["documentation"]
    text = check_doc_id(root, path, rid)
    anchor = None
    if row["suite"] == "0.1":
        matches = [h for h in headings(text) if re.match(re.escape(rid) + r"\s", h)]
        require(len(matches) == 1, f"Missing or ambiguous catalogue heading for {rid}")
        anchor = slug(matches[0])
    elif not row["executable"]:
        principle = PRINCIPLES[rid[0]]
        matches = [h for h in headings(text) if re.match(r"\d+\. " + principle + ":", h)]
        require(len(matches) == 1, f"Missing or ambiguous proposal heading for {rid}")
        # Ensure the ID appears inside the selected LGIR+S group.
        sections = re.split(r"^## +", text, flags=re.M)
        require(any(s.startswith(matches[0] + "\n") and re.search(r"\b" + rid + r"\b", s)
                    for s in sections), f"Wrong proposal group for {rid}")
        anchor = slug(matches[0])
    return link(rid, path, anchor)


def check_editorial(rows, expected, fields):
    require(set(rows) == set(expected), "Editorial record inventory differs")
    for rid, item in rows.items():
        require(set(item) == set(fields), "Unexpected editorial field: " + rid)
        for value in item.values():
            require(isinstance(value, str) and value.strip() == value and 0 < len(value) <= 250
                    and not re.search(r"[\n\r|<>\[\]{}\x00-\x1f]", value),
                    "Invalid or non-plain editorial cell: " + rid)


def table(lines, columns, rows):
    lines.extend(["| " + " | ".join(columns) + " |",
                  "| " + " | ".join(["---"] * len(columns)) + " |"])
    for row in rows:
        require(len(row) == len(columns) and all("|" not in value and "\n" not in value for value in row),
                "Invalid table cell")
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")


def validate_links(root, content):
    for target in re.findall(r"\]\(([^)]+)\)", content):
        path, _, anchor = unquote(target).partition("#")
        require(not path.startswith("/") and ".." not in Path(path).parts and "://" not in path,
                "Expected a local catalogue link")
        if path:
            dest = (root / path).resolve()
            require(dest.is_relative_to(root.resolve()) and dest.is_file(), "Missing link target: " + path)
            source = dest.read_text(encoding="utf-8") if anchor else ""
        else:
            source = content
        if anchor:
            require(anchor in {slug(h) for h in headings(source)}, "Missing heading anchor: " + target)


def render(root=ROOT):
    editorial = read(root, EDITORIAL)
    require(set(editorial) == {"scope", "reviewed_source_sha256", "rules", "operations"} and
            editorial["scope"] == "editorial_navigation_not_rag_source_or_assessment_evidence",
            "Invalid editorial boundary")
    # Deliberately fail even if a changed source still produces the same visible
    # table. Review changes before updating these explicit editorial pins.
    require(editorial["reviewed_source_sha256"] == {p: sha(root, p) for p in SOURCES},
            "Source metadata changed; review editorial descriptions and pins")
    registry, definitions, mapping, manifest = (read(root, p) for p in SOURCES)
    require(registry["review_only"] is True and registry["default_retrieval"] is False and
            definitions["contains_answer_values"] is False and definitions["review_only"] is True and
            definitions["default_retrieval"] is False, "Unexpected metadata boundary")
    rules = index(registry["records"], "id")
    defs = index(definitions["definitions"], "id")
    maps = index(mapping["records"], "id")
    operations = index(manifest["operations"], "name")
    selected = {rid for rid, row in rules.items() if row["executable"]}
    require(set(defs) == selected and set(maps) == set(rules) and
            all(d["contains_answer_values"] is False for d in defs.values()),
            "Registry, definition or mapping inventory or answer boundary differs")
    require(all(row["status"] == ("executable_pilot" if rid in selected else "proposal_only") and
                maps[rid]["test_status"] == row["status"] and
                maps[rid]["suite"] == row["suite"] for rid, row in rules.items()),
            "Inconsistent test status or suite")
    require(all(row["suite"] in {p[0] for p in PILOTS} for row in rules.values()), "Unknown pilot suite")
    require(all(row["suite"] == "0.3" and rid[0] in PRINCIPLES and
                PRINCIPLES[rid[0]] in maps[rid]["lgir_s"]["principles"]
                for rid, row in rules.items() if rid not in selected),
            "Unknown or inconsistent proposal group")
    require(all(op["read_only"] is True and op["assessment_model_allowed"] is False and
                op["access_class"] in {c[0] for c in CLASSES} for op in operations.values()),
            "Unexpected operation boundary")
    check_editorial(editorial["rules"], rules, ("description", "why_it_matters", "evidence"))
    check_editorial(editorial["operations"], operations, ("purpose", "returns", "limitations"))
    counts = Counter(rules[rid]["suite"] for rid in selected)
    proposed = len(rules) - len(selected)
    out = [
        "# AAET rule descriptions",
        "",
        "A reference for people planning, selecting and managing agent-assisted accessibility and experience testing.",
        "It is an editorial view of the current catalogue, not an assessment result or an independent source of test definitions.",
        "",
        f"**Catalogue:** {len(selected)} executable pilot tests, {proposed} proposed tests and {len(operations)} review operations ({len(rules) + len(operations)} entries in total).",
        "",
        "Executable means a bounded local pilot test is implemented; proposed means there is no executable test for that rule.",
        "The review operations are protocol-independent local reference contracts for a future integration, not deployed MCP tools or test execution capabilities.",
        "",
        "## Table of contents",
        "",
        section_link("How to read the tables"),
        section_link("Executable tests"),
    ]
    for _, name, _ in PILOTS:
        out.append("  " + section_link(name))
    out.append(section_link("Proposed tests"))
    for name in PRINCIPLES.values():
        out.append("  " + section_link(name))
    out.append(section_link("Future integration operations"))
    for _, name, _ in CLASSES:
        out.append("  " + section_link(name))
    out.extend([section_link("Further reading"), "", "## How to read the tables", "",
        "- **Rule ID:** the existing case or proposal identifier. Follow its linked documentation in an authorised reviewer context.",
        "- **Rule name:** the canonical title in the registry.",
        "- **What is evaluated:** the bounded behaviour or condition examined; for proposals, the intended condition.",
        "- **Why it matters:** the potential user benefit or risk addressed, not a measured impact or severity rating.",
        "- **Evidence required:** high-level types of observation; for proposals, suggested evidence, not an implemented method or established requirement.",
        "- **Related principles:** existing LGIR+S (Legible, Governable, Interpretable, Robust and Satisfactory) associations are provisional and not verified coverage. See the [requirements mapping](catalogue/requirements_mapping.json) for qualifications and related POUR+S and functional contexts.",
        "",
        "Use the actual person’s stated requirements to select relevant tests. A pass describes only the declared checks and observations for a particular configuration; it is not proof of conformance, legal compliance, security or satisfaction. Missing evidence, unselected tests and proposed rules are not passes. Synthetic calibration is not product testing or human research.",
        "",
        "This document is for people and authorised review use. It is not a current RAG ingestion candidate or an input to a model under assessment; linked evaluator sources and native answers remain isolated. Use the [release handoff](integration/RELEASE_HANDOFF.md) to maintain the audience boundaries.",
        "",
        "## Executable tests", "",
        f"**{len(selected)} implemented cases.** Pilot names indicate methods, not validated product coverage.",
        "",
    ])
    represented = []
    def rows_for(items):
        results = []
        for row in items:
            rid = row["id"]
            represented.append(rid)
            e = editorial["rules"][rid]
            principles = maps[rid]["lgir_s"]["principles"]
            results.append((rule_link(root, row), row["title"], e["description"],
                            e["why_it_matters"], e["evidence"],
                            ", ".join(principles) if principles else "Not established"))
        return results

    for suite, name, scope in PILOTS:
        out.extend(["### " + name, "", f"**Pilot {suite} — {counts[suite]} cases.** {scope}", ""])
        table(out, ("Rule ID", "Rule name", "What is evaluated", "Why it matters", "Evidence required", "Related principles"),
              rows_for([r for r in rules.values() if r["executable"] and r["suite"] == suite]))
    out.extend(["The separate [browser assurance gate](integration/BROWSER_ASSURANCE.md) calibrates synthetic browser/DOM/accessibility-tree and reader-recovery controls. It is not an extra catalogue test or a real assistive-technology assessment.", "",
        "## Proposed tests", "",
        f"**{proposed} non-executable candidates.** The evidence suggestions below are editorial planning guidance derived from each original proposal; the procedure, observations and verdict criteria still need independent implementation and review. Grouping uses the original LGIR+S category, not verified coverage.",
        ""])
    for prefix, principle in PRINCIPLES.items():
        items = [r for r in rules.values() if not r["executable"] and r["id"].startswith(prefix)]
        out.extend(["### " + principle, "", f"**{len(items)} proposed tests.**", ""])
        table(out, ("Rule ID", "Rule name", "What would be evaluated", "Why it matters", "Proposed evidence", "Related principles"),
              rows_for(items))
    require(Counter(represented) == Counter(rules.keys()), "Missing or duplicated rendered test IDs")
    out.extend(["## Future integration operations", "",
                f"**{len(operations)} read-only review operations.** These local reference contracts require independent operator authorisation. They do not provide a running MCP service or an execution, write or approval interface.", ""])
    rendered_ops = []
    for access, heading, label in CLASSES:
        out.extend(["### " + heading, ""])
        rows = []
        for name, operation in operations.items():
            if operation["access_class"] != access:
                continue
            check_doc_id(root, "integration/operation_manifest.json", name)
            e = editorial["operations"][name]
            rows.append((link(name, "integration/operation_manifest.json"), e["purpose"],
                         link(e["returns"], operation["output_schema"]), label, e["limitations"]))
            rendered_ops.append(name)
        table(out, ("Operation", "Purpose", "Information returned", "Access requirements", "Limitations"), rows)
    require(Counter(rendered_ops) == Counter(operations.keys()), "Missing or duplicated rendered operations")
    out.extend(["## Further reading", "",
        "- [Testing and evidence guidance](guidance/Testing_and_Evidence.md) and [user evidence guide](AAET_User_Evidence_Guide.md): planning observations and research with people.",
        "- [Test registry](catalogue/test_registry.json) and [definitions and selection](integration/TEST_DEFINITIONS_AND_SELECTION.md): exact IDs, canonical locators and selection metadata.",
        "- [Test definition manifest](catalogue/test_definition_manifest.json): controlled evaluation metadata; not an answer key.",
        "- [Proposal dispositions](catalogue/pilot03_disposition.json) and [relationships](catalogue/proposal_relationships.json): current status and related cases, not coverage mappings.",
        "- [Requirements mapping](catalogue/requirements_mapping.json): provisional LGIR+S, POUR+S and functional contexts.",
        "- [Test management](integration/TEST_MANAGEMENT.md): evidence, findings, regression and human-owned decisions.",
        "- [Final integration readiness](integration/FINAL_READINESS.md) and [release handoff](integration/RELEASE_HANDOFF.md): permissions, operation contracts and versioned distribution.",
        "",
        "Maintenance: this view is generated from the current registry, definition metadata, requirements mapping and operation manifest plus separately reviewed plain-English descriptions. Review source changes before updating the editorial pins; regenerate with `python aaet_rule_descriptions.py --write` and verify with `python aaet_rule_descriptions.py --check`. See [AGENTS.md](AGENTS.md).",
        ""])
    content = "\n".join(out)
    validate_links(root, content)
    return content


def check(root=ROOT):
    require((root / OUTPUT).read_text(encoding="utf-8") == render(root),
            "Rule descriptions are stale or edited; review inputs and regenerate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.write:
        (ROOT / OUTPUT).write_text(render(), encoding="utf-8")
        print("Generated AAET rule descriptions (review navigation only).")
    else:
        check()
        print("Verified exact AAET rule and operation inventory, source pins, links and rendered catalogue.")


if __name__ == "__main__":
    main()
