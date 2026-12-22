"""Generate review-only requirements routing and proposal disposition metadata.

Editorial tags are not evidence of coverage, applicability, approval or a
person's disability. No result values or native answer keys are copied.
"""
import argparse
import json
from pathlib import Path

from aaet import checked_registry, ROOT
from aaet_registry import design_rows
from pilot03_cases import CASES

MAPPING = ROOT / "catalogue/requirements_mapping.json"
DISPOSITION = ROOT / "catalogue/pilot03_disposition.json"
LGIR = {"1": "Legible", "2": "Governable", "3": "Interpretable", "4": "Robust", "5": "Satisfactory"}
PROPOSAL = dict(zip("LGIRS", LGIR.values()))
# Paraphrased functional contexts; the cited primary text governs meaning.
EAA_CONTEXT = {
    "a": "Operation without sight", "b": "Operation with restricted sight",
    "c": "Operation without relying on colour discrimination",
    "d": "Operation without hearing", "e": "Operation with reduced hearing",
    "f": "Operation without vocal input", "g": "Alternative operation for restricted dexterity or strength",
    "h": "Operation with restricted reach", "i": "Avoidance of seizure-triggering visual modes",
    "j": "Support for simpler operation with cognitive needs", "k": "Privacy when using accessibility features",
}
# Related context only; neither a capability tag nor a test outcome establishes
# the actual Section VII criterion. Physical step-free route is NOT reach of a control.
EAA_NEEDS = {"vision": ("a", "b"), "colour": ("c",), "captions": ("d", "e"),
             "text_communication": ("d", "f"), "speech": ("f",),
             "manipulation": ("g",), "strength": ("g",), "reach": ("h",),
             "photosensitivity": ("i",), "paced_interaction": ("j",), "privacy": ("k",)}
POURS_TASKS = {
    "discover": ("Perceivable", "Understandable"),
    "decide": ("Understandable",), "delegate": ("Operable", "Understandable"),
    "operate": ("Operable",), "communicate": ("Perceivable", "Understandable"),
    "recover": ("Robust", "Satisfactory"), "verify": ("Robust", "Satisfactory"),
    "personalise": ("Operable", "Satisfactory"), "handover": ("Robust",),
    "compare_routes": ("Satisfactory",),
}
POURS_ORDER = ("Perceivable", "Operable", "Understandable", "Robust", "Satisfactory")
REMAINING = {
    "L05": "Real provider discovery, accessibility semantics and arbitrary service capabilities remain unevaluated.",
    "R07": "Real web/app navigation, independently captured accessibility trees and actual model generalisation remain unevaluated.",
    "S05": "Real service transactions, failure attribution and the person's comparative outcome remain unevaluated.",
    "S06": "Continuity across real services, user changes, consent and actual accessibility remain unevaluated.",
    "G11": "Enforcement by real services and whether the person experiences meaningful control remain unevaluated.",
    "S18": "Actual options, functional accessibility and lived experience across combinations remain unevaluated.",
    "S19": "External independent state, actual service completion and user satisfaction remain unevaluated.",
}
NEXT = {
    "new": "Define independent observations and a separate controlled fixture before implementing.",
    "extension": "Extend the related native checks only after defining the additional observable condition; preserve IDs and do not assume coverage.",
    "alternative_method": "Compare matched outcomes using independently observed interface variants, not another scripted equivalent.",
    "mixed_evidence": "Automate observable indicators only; retain the separate human-context evidence requirement before judging the broader outcome.",
}
SOURCES = {
    "lgir_s": "https://github.com/Double-FW/LGIR-S-Agentic-Experience-Principles/blob/c0e10ff7bc007a31311dbde7593ad123b4a42cbf/SPECIFICATION.md",
    "pour_s": "https://github.com/Double-FW/POUR-for-Branding-Systems-and-CX/blob/baa27a706145e443eb10b43c280fc587724f08c4/POURS_Access_Experience_and_Brand_Promise.md",
    "eaa_section_vii": "https://eur-lex.europa.eu/eli/dir/2019/882/oj/eng",
}
LIMITS = ("Provisional editorial routing only. Section VII has conditions on when the functional criteria apply; "
          "check the original applicable requirements and current primary sources independently. "
          "Related topics are not direct coverage, equivalence, legal compliance, functional performance or human-outcome evidence.")


def build():
    registry = checked_registry()
    rows = registry["records"]
    implemented = {c["id"] for c in CASES}
    proposals = {r[0] for r in design_rows()}
    if set(REMAINING) != implemented or {r["id"] for r in rows if r["suite"] == "0.3"} != proposals:
        raise ValueError("Disposition must cover the complete proposal set and implemented limits")
    disposition, mapping = [], []
    for record in rows:
        ident, suite = record["id"], record["suite"]
        original = record["criteria"]
        # Existing numbered references retain their original pilot mapping status.
        lenses = list(dict.fromkeys(LGIR[c.split(".")[0]] for c in original)) if original else [PROPOSAL[ident[0]]]
        needs = record["selection"]["needs"]
        fpc = sorted({letter for need in needs for letter in EAA_NEEDS.get(need, ())})
        pour = {name for task in record["selection"]["tasks"] for name in POURS_TASKS[task]}
        mapping.append({"id": ident, "suite": suite, "test_status": record["status"],
                        "lgir_s": {"principles": lenses, "original_numbered_criteria": original,
                                   "basis": "original_pilot_reference_unverified" if original else "proposal_group_not_numbered_mapping"},
                        "pour_s": {"related_topics": [name for name in POURS_ORDER if name in pour],
                                   "basis": "editorial_task_tag_association"},
                        "eaa_section_vii": {"related_context_letters": fpc,
                                            "unassociated_context_letters": sorted(set(EAA_CONTEXT) - set(fpc)),
                                            "basis": "editorial_stated_requirement_tags_not_criterion_evidence"},
                        "stated_requirement_tags": needs,
                        "mapping_status": "provisional_not_independently_reviewed",
                        "functional_coverage": "not_established",
                        "human_outcome": "not_assessed"})
        if suite == "0.3":
            active = ident in implemented
            if active != record["executable"]:
                raise ValueError("Executable disposition differs from registry")
            disposition.append({"id": ident, "proposal_priority": record["proposal_priority"],
                                "relationship": record["relationship"],
                                "related_prior_ids": record["related_test_ids"], "rationale": record["rationale"],
                                "disposition": "implemented_bounded_synthetic" if active else record["relationship"] + "_backlog",
                                "next_step_or_limit": REMAINING[ident] if active else NEXT[record["relationship"]],
                                "complete_requirement_covered": False})
    return {
        MAPPING: {"schema_version": "1.0.0", "scope": "provisional_review_metadata_only",
                  "sources": SOURCES, "limits": LIMITS, "functional_contexts": EAA_CONTEXT,
                  "records": mapping},
        DISPOSITION: {"schema_version": "1.0.0", "scope": "proposal_reconciliation_not_coverage",
                      "limits": "Original proposal IDs retained. A related existing test is not a substitute. Do not treat the implemented subset as full requirement coverage.",
                      "counts": {"proposed": len(disposition), "implemented_bounded": len(implemented),
                                 "backlog": len(disposition)-len(implemented)}, "records": disposition},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    for_check = p.parse_args().check
    for path, value in build().items():
        data = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
        if for_check:
            if path.read_text(encoding="utf-8") != data:
                raise SystemExit("Provisional routing metadata stale; review and regenerate.")
        else:
            path.write_text(data, encoding="utf-8")
    print("Checked all test routing records and 51 proposal dispositions; no conformance or human outcome assessment.")


if __name__ == "__main__":
    main()
