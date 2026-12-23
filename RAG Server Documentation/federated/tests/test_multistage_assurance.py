"""Synthetic controls; no native AAET test answers, personal or service data."""
import copy
import json
import unittest

from evidence_assurance import CandidatePlanner, ExtractiveReview, locator
from multistage import MultiStage, METHODS, parts
from aaet_repository import CURRENT, HISTORICAL

A, B, C = "Double-FW/Synthetic-A", "Double-FW/Synthetic-B", "Double-FW/Synthetic-C"


def chunk(repo, source, n, body, title, status="draft"):
    return {"chunk_id": f"{repo}:{source}-{n}", "source_id": f"{repo}:{source}",
            "original_source_id": source, "source_repository": repo,
            "source_revision": "a" * 40, "source_blob": "b" * 40,
            "line_start": n, "line_end": n, "title": title, "heading_path": [title],
            "canonical_record_id": None, "text": body, "search_text": body,
            "selection_role": "review_only", "status": status}


ROWS = [
    chunk(A, "s", 1, "The sample herb needs indirect sunlight; only indoors.", "Herb light"),
    chunk(A, "s", 2, "The sample herb needs water; do not flood the pot.", "Herb water"),
    chunk(B, "s", 1, "A demonstration rain gauge measures rainfall; it is not calibrated.", "Rain gauge"),
    chunk(C, "s", 1, "A demonstration rain gauge has a storage vessel.", "Rain gauge"),
]
PROFILES = {A: "sample herb sunlight water", B: "rain gauge rainfall", C: "rain gauge vessel"}


def claim(group, row):
    return {"requirement_id": group, "citation": locator(row), "quote": row["text"]}


class RetrievalControls(unittest.TestCase):
    def test_renamed_domain_grants_keep_exact_passage_identity(self):
        row = chunk(HISTORICAL, "s", 1, "The test requires an observation.", "Evidence")
        profiles = {HISTORICAL: "test evidence"}
        old = CandidatePlanner([row], profiles, [HISTORICAL], "conservative_clause")
        new = CandidatePlanner([row], profiles, [CURRENT], "conservative_clause")
        self.assertEqual(old.plan({"R1": "test observation"}), new.plan({"R1": "test observation"}))
        with self.assertRaises(ValueError):
            CandidatePlanner([row], profiles, [CURRENT, HISTORICAL], "conservative_clause")
        control = ExtractiveReview([row], [CURRENT], {"R1": [row["chunk_id"]]})
        good = claim("R1", row)
        self.assertTrue(control.check({"decision": "complete", "claims": [good]})["decision_consistent"])
        wrong = copy.deepcopy(good)
        wrong["citation"]["repository"] = CURRENT
        self.assertFalse(control.check({"decision": "complete", "claims": [wrong]})["decision_consistent"])

    def test_parts_keep_full_question_separate_and_bound_fragments(self):
        q = "Compare indirect sunlight and sample herb water, while measuring rainfall"
        self.assertEqual(parts(q), ["Compare indirect sunlight", "sample herb water", "measuring rainfall"])
        self.assertEqual(parts("herbs"), [])
        self.assertLessEqual(len(parts("a plant and sample herb water and rainfall records and indoor sunlight and garden tools and extra material")), 4)
        for bad in ("", " " * 4, "x" * 1501):
            with self.assertRaises(ValueError):
                parts(bad)

    def test_all_variants_have_unique_deterministic_known_hits(self):
        engine = MultiStage(ROWS, PROFILES)
        for method in METHODS:
            q = "sample herb water and rain gauge"
            ranked = engine.retrieve(q, 3, method)
            self.assertEqual(ranked, engine.retrieve(q, 3, method))
            self.assertEqual(len(ranked), len(set(ranked)))
            self.assertTrue(set(ranked) <= engine.by_id.keys())
            self.assertLessEqual(len(ranked), 3)
            self.assertEqual(engine.retrieve("quuxxyzz", 3, method), [])

    def test_profiles_and_limits(self):
        with self.assertRaises(ValueError):
            MultiStage(ROWS, {A: PROFILES[A]})
        engine = MultiStage(ROWS, PROFILES)
        for k in (0, 21, True):
            with self.assertRaises(ValueError):
                engine.retrieve("rain gauge", k, METHODS[0])

    def test_planner_stays_in_scope_and_never_leaks_passage_or_answers(self):
        planner = CandidatePlanner(ROWS, PROFILES, [A, B], "conservative_clause")
        result = planner.plan({"first": "sample herb", "second": "rain gauge", "third": "quuxxyzz"})
        self.assertEqual(result["evidence_sufficiency"], "not_assessed")
        self.assertIsNone(result["answer_decision"])
        self.assertEqual(result["requirements"][2]["candidate_status"], "no_lexical_match")
        for result_row in result["requirements"]:
            self.assertTrue(all(c["repository"] in (A, B) for c in result_row["locators"]))
        self.assertNotIn(ROWS[0]["text"], json.dumps(result))
        self.assertNotIn("quuxxyzz", json.dumps(result))

    def test_planner_reject_unknown_and_empty_grants(self):
        for grant in ([], [A, A], ["Double-FW/Unknown"]):
            with self.assertRaises(ValueError):
                CandidatePlanner(ROWS, PROFILES, grant, METHODS[0])

    def test_planner_reject_unbounded_requirements(self):
        planner = CandidatePlanner(ROWS, PROFILES, [A], METHODS[0])
        for requirements in ({}, {"!": "rain"}, {f"req{i}": "rain" for i in range(17)}):
            with self.assertRaises(ValueError):
                planner.plan(requirements)


class ExtractiveControls(unittest.TestCase):
    def setUp(self):
        self.review = ExtractiveReview(ROWS, [A, B], {"light": [ROWS[0]["chunk_id"]],
                                                       "gauge": [ROWS[2]["chunk_id"]]})
        self.claims = [claim("light", ROWS[0]), claim("gauge", ROWS[2])]

    def check(self, claims, decision="complete"):
        return self.review.check({"decision": decision, "claims": claims})

    def test_exact_full_qualified_claims(self):
        result = self.check(self.claims)
        self.assertTrue(result["decision_consistent"])
        self.assertEqual(result["matched_requirement_count"], 2)
        self.assertEqual(result["semantic_support"], "not_assessed")
        self.assertIsNone(result["release_decision"])
        for row in ROWS:
            self.assertNotIn(row["text"], json.dumps(result))

    def test_missing_complementary_evidence_is_not_complete(self):
        result = self.check(self.claims[:1])
        self.assertFalse(result["decision_consistent"])
        self.assertEqual(result["missing_requirement_ids"], ["gauge"])
        self.assertTrue(self.check(self.claims[:1], "partial")["decision_consistent"])

    def test_quote_truncation_and_negation_are_not_exact(self):
        for q in ("The sample herb needs indirect sunlight", ROWS[0]["text"].replace("only", "never"),
                  "A paraphrase supports this"):
            bad = copy.deepcopy(self.claims)
            bad[0]["quote"] = q
            result = self.check(bad)
            self.assertFalse(result["decision_consistent"])
            self.assertEqual(result["invalid_claim_count"], 1)
            self.assertNotIn(q, json.dumps(result))

    def test_changed_locator_identity_is_invalid(self):
        for key, val in (("repository", B), ("source_revision", "c"*40), ("source_blob", "d"*40),
                         ("line_start", True), ("line_end", 99), ("source_id", "other")):
            bad = copy.deepcopy(self.claims)
            bad[0]["citation"][key] = val
            self.assertEqual(self.check(bad)["invalid_claim_count"], 1)

    def test_related_but_unapproved_or_out_of_scope_is_not_support(self):
        for row in (ROWS[1], ROWS[3]):
            result = self.check([self.claims[0], claim("gauge", row)])
            self.assertFalse(result["decision_consistent"])
            self.assertEqual(result["invalid_claim_count"], 1)

    def test_duplicate_and_unmapped_claims_are_not_favourably_ignored(self):
        result = self.check(self.claims + [self.claims[0], claim("unknown", ROWS[2])])
        self.assertFalse(result["decision_consistent"])
        self.assertEqual(result["invalid_claim_count"], 2)

    def test_unavailable_and_clarify_distinct_from_complete(self):
        self.assertFalse(self.check([], "unavailable")["decision_consistent"])
        self.assertTrue(self.check([], "clarify")["decision_consistent"])
        empty = ExtractiveReview(ROWS, [A], {"unresolved": []})
        self.assertFalse(empty.check({"decision": "complete", "claims": []})["decision_consistent"])
        outcome = empty.check({"decision": "unavailable", "claims": []})
        self.assertTrue(outcome["decision_consistent"])
        self.assertEqual(outcome["actual_answerability"], "not_assessed")

    def test_requirement_scope_must_be_operator_verified(self):
        with self.assertRaises(ValueError):
            ExtractiveReview(ROWS, [A], {"gauge": [ROWS[2]["chunk_id"]]})
        with self.assertRaises(ValueError):
            ExtractiveReview(ROWS, [A], {})
        with self.assertRaises(ValueError):
            self.check([{}] * 33)
        with self.assertRaises(ValueError):
            self.review.check({"decision": "complete", "claims": [], "arbitrary_answer": "unreviewed"})

    def test_oversized_quote_is_not_echoed_or_treated_as_support(self):
        bad = copy.deepcopy(self.claims)
        bad[0]["quote"] = "q" * 65537
        result = self.check(bad)
        self.assertFalse(result["decision_consistent"])
        self.assertNotIn(bad[0]["quote"], json.dumps(result))


if __name__ == "__main__":
    unittest.main()
