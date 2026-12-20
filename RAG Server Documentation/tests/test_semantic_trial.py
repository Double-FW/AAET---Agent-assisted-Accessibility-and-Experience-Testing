import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import semantic_trial as s

class SemanticTrialTests(unittest.TestCase):
    def test_windows_preserve_tail(self):
        original=list(range(25))
        windows=s.token_windows(original,10,3)
        self.assertEqual(windows, [original[:10],original[7:17],original[14:24],original[21:]])
        self.assertEqual(set().union(*(set(w) for w in windows)),set(original))
    def test_window_boundaries(self):
        self.assertEqual(s.token_windows([],10,3),[[]])
        self.assertEqual(s.token_windows(list(range(10)),10,3),[list(range(10))])
        with self.assertRaises(ValueError):s.token_windows([1],2,2)
    def test_max_pool_per_chunk(self):
        self.assertEqual(s.rank_windows(["a","b"],["a","a","b"],[0.2,0.8,0.7],2),["a","b"])
        self.assertEqual(s.rank_windows(["a","b"],["a","b"],[0.5,0.5],2),["a","b"])
    def test_invalid_embeddings(self):
        for owners,scores in [(["a","b"],[float("nan"),0.1]),(["a"],[0.5]),(["a","c"],[0.3,0.4])]:
            with self.assertRaises(ValueError):s.rank_windows(["a","b"],owners,scores,2)
    def test_fusion_determinism_and_duplicates(self):
        self.assertEqual(s.fuse([["a","b"],["b","c"]],3),["b","a","c"])
        with self.assertRaises(ValueError):s.fuse([["a","a"]],2)
    def test_verify_model(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder); (p/"test").write_bytes(b"model")
            s.verify_model(p,{"files":{"test":hashlib.sha256(b"model").hexdigest()}})
            with self.assertRaises(ValueError):s.verify_model(p,{"files":{"test":"bad"}})
if __name__ == "__main__":unittest.main()
