import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from document_trial import DocumentTrial, diagnostics, METHODS, fuse
from test_federated import record, case
import federated as f


def chunk(repo, id, text, sid="S1", path="guide.md"):
    return dict(record(repo, sid=sid, id=id, text=text),
                source_id=repo + ":" + sid, source_path=path)


class DocumentTrialTests(unittest.TestCase):
    def setUp(self):
        self.chunks = [chunk("Double-FW/A", "one", "Example text"),
                       chunk("Double-FW/A", "two", "Example text details"),
                       chunk("Double-FW/B", "one", "Example text"),
                       chunk("Double-FW/C", "one", "unrelated facts")]

    def test_scoped_document_identity(self):
        engine = DocumentTrial(self.chunks)
        self.assertEqual(engine.documents, 3)
        self.assertEqual(set(engine.plan("Example text")["documents"]), {"Double-FW/A:S1", "Double-FW/B:S1"})

    def test_document_first_alternates_documents(self):
        engine = DocumentTrial(self.chunks)
        r = engine.retrieve("document_first", "Example text", 3)
        self.assertEqual(len(r), 3)
        self.assertNotEqual(engine.by_id[r[0]]["source_id"], engine.by_id[r[1]]["source_id"])

    def test_unique_bounded_deterministic_results(self):
        engine = DocumentTrial(self.chunks)
        for method in METHODS:
            for k in (0, 1, 20):
                ranked = engine.retrieve(method, "Example text", k)
                self.assertLessEqual(len(ranked), k)
                self.assertEqual(len(ranked), len(set(ranked)))
                self.assertEqual(ranked, engine.retrieve(method, "Example text", k))
                self.assertTrue(set(ranked).issubset(engine.by_id))

    def test_absent_query_does_not_invent_passages(self):
        engine = DocumentTrial(self.chunks)
        for method in METHODS:
            self.assertEqual(engine.retrieve(method, "zzzzzzz", 20), [])

    def test_reject_unscoped_or_colliding_identity(self):
        with self.assertRaises(ValueError):
            DocumentTrial([record()])
        with self.assertRaises(ValueError):
            DocumentTrial(self.chunks + [self.chunks[0]])
        with self.assertRaises(ValueError):
            DocumentTrial(self.chunks + [chunk("Double-FW/A", "three", "text", path="different.md")])

    def test_document_hit_is_not_passage_hit(self):
        engine = DocumentTrial(self.chunks)
        rows = f.score([case()], self.chunks, lambda query, k: [self.chunks[0]["chunk_id"]])
        row = diagnostics([case()], rows, self.chunks, engine)[0]
        self.assertEqual(row["shortlisted_source_complete@10"], 1)
        self.assertEqual(row["complete@20"], 0)
        self.assertEqual(row["missing_group_diagnostics_at_20"], [
            {"group": "b", "shortlist_status": "document_selected_passage_missing"}])

    def test_expected_document_missing(self):
        engine = DocumentTrial(self.chunks)
        q = case()
        q["question"] = "unrelated facts"
        rows = f.score([q], self.chunks, lambda query, k: engine.retrieve("document_first", query, k))
        row = diagnostics([q], rows, self.chunks, engine)[0]
        self.assertEqual(row["shortlisted_source_complete@10"], 0)
        self.assertTrue(all(g["shortlist_status"] == "expected_document_not_shortlisted"
                            for g in row["missing_group_diagnostics_at_20"]))

    def test_rank_fusion_deduplicates(self):
        self.assertEqual(fuse([(["a", "a", "b"], 1), (["b"], 1)]), ["b", "a"])


if __name__ == "__main__":
    unittest.main()
