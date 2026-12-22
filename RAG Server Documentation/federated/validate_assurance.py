"""Check metadata-only review plumbing against the locked public corpus.

This is a structural integration exercise using one non-AAET passage, not an
independent judgement that any retrieved passage answers a real question.
"""
import argparse
import json
from pathlib import Path

import federated as f
from evidence_assurance import CandidatePlanner, ExtractiveReview, locator
from evaluate_multistage import SELECTED

REPO = "Double-FW/Accessible-Typography-for-UX-and-Brand-Systems"


def validate(root):
    lock = json.loads((f.HERE / "corpus_lock.json").read_bytes())
    profiles = json.loads((f.HERE / "domain_profiles.json").read_bytes())
    chunks = f.load_corpus(lock, root)
    planner = CandidatePlanner(chunks, profiles, [REPO], SELECTED)
    checked = planner.plan({"sample": "typeface legibility", "absent": "qzxyqzxyqzxyqzxy"}, 3)
    sample, absent = checked["requirements"]
    if (not sample["locators"] or absent["candidate_count"] != 0
            or any(loc["repository"] != REPO for loc in sample["locators"])
            or checked["evidence_sufficiency"] != "not_assessed" or checked["answer_decision"] is not None):
        raise ValueError("Scoped candidate planner mismatch")
    # A purely structural fixture: re-resolve one locator and use its full
    # bytes privately. This does not confer semantic approval on the passage.
    chosen = next(c for c in chunks if c["chunk_id"] == sample["locators"][0]["chunk_id"])
    if locator(chosen) != sample["locators"][0]:
        raise ValueError("Incorrect candidate locator")
    review = ExtractiveReview(chunks, [REPO], {"structural_fixture": [chosen["chunk_id"]], "unknown": []})
    claim = {"requirement_id": "structural_fixture", "citation": locator(chosen), "quote": chosen["text"]}
    result = review.check({"decision": "partial", "claims": [claim]})
    overclaim = review.check({"decision": "complete", "claims": [claim]})
    altered = review.check({"decision": "partial", "claims": [dict(claim, quote=chosen["text"] + " altered")]})
    if (not result["decision_consistent"] or overclaim["decision_consistent"]
            or altered["invalid_claim_count"] != 1 or result["missing_requirement_ids"] != ["unknown"]
            or result["semantic_support"] != "not_assessed"):
        raise ValueError("Scoped extractive controls did not distinguish the expected cases")
    # Never print the query, passage, answer, IDs, or reports.
    print("Verified scoped pinned candidate planning and exact, incomplete and altered claim controls; no semantic judgement.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos", type=Path, required=True)
    validate(parser.parse_args().repos)
