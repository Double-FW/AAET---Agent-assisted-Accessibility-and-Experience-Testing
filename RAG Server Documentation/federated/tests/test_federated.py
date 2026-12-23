import copy
import gzip
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P))
import federated as f

def record(repo="Double-FW/A",sid="S1",id="one",text="Example text"):
    return {"source_repository":repo,"source_revision":"a"*40,"source_id":sid,"source_path":"guide.md","source_blob":"b"*40,
            "chunk_id":repo+":"+id,"text":text,"search_text":text,"heading_path":["Guide"],"title":"Guide","line_start":1,"line_end":1,
            "authority":"guidance","status":"unknown","approval_status":"unknown","licence":"unknown","selection_role":"review_only",
            "structured_pointer":None,"canonical_record_id":None}
def fixture():
    c=record()
    entry={"repository":c["source_repository"],"source_revision":c["source_revision"],"source_count":1,"chunk_count":1}
    inv=dict(schema_version="1.1.0",source_repository=entry["repository"],source_revision=entry["source_revision"],source_count=1,
             sources=[dict(id=c["source_id"],path=c["source_path"],git_blob=c["source_blob"])])
    manifest=dict(schema_version="1.1.0",source_repository=entry["repository"],source_revision=entry["source_revision"],source_count=1,chunk_count=1,review_only=True,default_retrieval=False)
    return entry,inv,manifest,[c],{"guide.md":["Example text"]}
def anchor(repo):
    return {"source_id":repo+":S1","phrase":"Example text"}
def case():
    return {"id":"D1","family":"f","category":"multi_evidence","perspective":"person","question":"Example text","response":"complete","lenses":["Legible"],"groups":[{"id":"a","alternatives":[anchor("Double-FW/A")]},{"id":"b","alternatives":[anchor("Double-FW/B")]}],"misleading":[],"must":["Preserve scope"]}

class Federated(unittest.TestCase):
    def test_renamed_clone_directory_and_fetch_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            canonical = root / f.CURRENT.split("/")[1]
            legacy = root / f.HISTORICAL.split("/")[1]
            self.assertEqual(f.clone_path(root, f.HISTORICAL), canonical)
            legacy.mkdir()
            self.assertEqual(f.clone_path(root, f.HISTORICAL), legacy)
            canonical.mkdir()
            with self.assertRaises(ValueError):
                f.clone_path(root, f.HISTORICAL)
            legacy.rmdir()
            self.assertEqual(f.clone_path(root, f.HISTORICAL), canonical)
            canonical.rmdir()
            lock = json.loads((P/"corpus_lock.json").read_text())
            lock["repositories"] = [r for r in lock["repositories"] if r["repository"] == f.HISTORICAL]
            with patch.object(f.subprocess, "run") as clone, patch.object(f, "git"):
                f.local_clones(lock, root)
            clone.assert_called_once_with(["git", "clone", "--no-checkout",
                                          "https://github.com/" + f.CURRENT + ".git",
                                          str(canonical)], check=True)

    def test_provenance_scope_and_namespacing(self):
        res=f.validate_records(*fixture())
        self.assertEqual(res[0]["source_id"],"Double-FW/A:S1")
        self.assertEqual(res[0]["original_source_id"],"S1")
        self.assertEqual(res[0]["status"],"unknown")
    def test_corrupt_blob(self):
        e,i,m,c,l=fixture(); c[0]["source_blob"]="0"*40
        with self.assertRaises(ValueError):f.validate_records(e,i,m,c,l)
    def test_wrong_repository(self):
        e,i,m,c,l=fixture(); c[0]["source_repository"]="Double-FW/B"
        with self.assertRaises(ValueError):f.validate_records(e,i,m,c,l)
    def test_wrong_span(self):
        e,i,m,c,l=fixture(); c[0]["text"]="fabricated"
        with self.assertRaises(ValueError):f.validate_records(e,i,m,c,l)
    def test_nonreview_mode(self):
        e,i,m,c,l=fixture(); m["default_retrieval"]=True
        with self.assertRaises(ValueError):f.validate_records(e,i,m,c,l)
    def test_unscoped_id(self):
        e,i,m,c,l=fixture(); c[0]["chunk_id"]="one"
        with self.assertRaises(ValueError):f.validate_records(e,i,m,c,l)
    def test_duplicate_chunk(self):
        e,i,m,c,l=fixture(); c.append(c[0]); e["chunk_count"]=m["chunk_count"]=2
        with self.assertRaises(ValueError):f.validate_records(e,i,m,c,l)
    def test_lock_and_private_exclusion(self):
        lock=json.loads((P/"corpus_lock.json").read_text())
        f.validate_lock(lock)
        lock["repositories"][0]["visibility"]="private"
        with self.assertRaises(ValueError):f.validate_lock(lock)
    def test_reject_paths(self):
        for path in ("../private","/etc/passwd","a/../../b","a\\b","a//b"):
            with self.assertRaises(ValueError):f.safe_path(path)
    def test_decoded_shard_integrity(self):
        body=(json.dumps(record())+"\n").encode()
        enc=gzip.compress(body)
        inv={"inventory":"fixture"}
        man={"shards":[{"path":"chunks-001.jsonl.gz","bytes":len(body),"records":1,"decoded_sha256":f.digest(body)}],"corpus_sha256":f.digest(body)}
        entry={"export_revision":"a"*40,"package_path":"pkg"}
        def read(repo,rev,path):
            return {"pkg/chunks-001.jsonl.gz":enc,"pkg/Source_Inventory.json":json.dumps(inv).encode(),"pkg/chunk_manifest.json":json.dumps(man).encode()}[path]
        with patch.object(f,"read",side_effect=read):
            self.assertEqual(len(f.snapshot_files(None,entry)[2]),1)
            man["shards"][0]["decoded_sha256"]="0"*64
            with self.assertRaises(ValueError):f.snapshot_files(None,entry)
    def test_repo_hit_is_not_passage(self):
        chunks=[dict(record("Double-FW/A"),source_id="Double-FW/A:S1"),
                dict(record("Double-FW/B"),source_id="Double-FW/B:S1"),
                dict(record("Double-FW/B",id="other",text="Unrelated text"),source_id="Double-FW/B:S2")]
        r=f.score([case()],chunks,lambda q,k:[chunks[0]["chunk_id"],chunks[2]["chunk_id"]])[0]
        self.assertEqual(r["repo_complete@5"],1)
        self.assertEqual(r["repo_evidence_recall@5"],0.5)
        self.assertEqual(r["source_complete@5"],0)
        self.assertEqual(r["complete@5"],0)
    def test_same_local_source_id_different_repository(self):
        chunks=[dict(record("Double-FW/A"),source_id="Double-FW/A:S1"),dict(record("Double-FW/B"),source_id="Double-FW/B:S1")]
        self.assertEqual(f.v2.resolve(anchor("Double-FW/A"),chunks),{"Double-FW/A:one"})
        row=f.score([case()],chunks,lambda q,k:[x["chunk_id"] for x in chunks])[0]
        self.assertEqual(row["complete@5"],1)
    def test_unknown_not_pass(self):
        q=case();q["groups"]=[];q["response"]="unavailable";q["category"]="no_answer"
        c=dict(record(),source_id="Double-FW/A:S1")
        row=f.score([q],[c],lambda q,k:[])[0]
        self.assertIsNone(row["decision_correct"])
        self.assertNotIn("complete@5",row)
    def test_diversification_is_not_oracle(self):
        cs=[record("Double-FW/A",id=str(i),text="Example text") for i in range(4)]+[record("Double-FW/B",id="different",text="Example text")]
        engine=f.RepositoryDiversified(cs)
        first=engine.retrieve("Example text",5)
        self.assertEqual(first,engine.retrieve("Example text",5))
        self.assertEqual(len(first),len(set(first)))
        self.assertEqual(engine.retrieve("absentword",5),[])
    def test_routed_requires_exact_approved_domains(self):
        cs=[dict(record("Double-FW/A"),source_id="Double-FW/A:S1"),dict(record("Double-FW/B"),source_id="Double-FW/B:S1")]
        with self.assertRaises(ValueError):f.RoutedLexical(cs,{"Double-FW/A":"Example text"})
        engine=f.RoutedLexical(cs,{"Double-FW/A":"Example text A","Double-FW/B":"Example text B"})
        self.assertEqual(set(engine.retrieve("Example text",2)),{x["chunk_id"] for x in cs})
    def test_generation_extension_preserves_baseline(self):
        old=json.loads((P/"baseline_19"/"corpus_lock.json").read_text())
        new=json.loads((P/"corpus_lock.json").read_text())
        self.assertEqual(len(old["repositories"]),19)
        self.assertEqual(len(new["repositories"]),20)
        self.assertEqual([x for x in new["repositories"] if x["repository"]!="Double-FW/The-Little-Book-of-Accessibility"],old["repositories"])
        for split,added in (("development",4),("challenge",2)):
            before=json.loads((P/"baseline_19"/(split+".json")).read_text())["questions"]
            after=json.loads((P/(split+".json")).read_text())["questions"]
            self.assertEqual(after[:len(before)],before)
            self.assertEqual(len(after),len(before)+added)
            self.assertTrue(all(any(a["source_id"].startswith("Double-FW/The-Little-Book-of-Accessibility:") for g in q["groups"] for a in g["alternatives"]) for q in after[len(before):]))
    def test_invalid_adapter_result(self):
        c=dict(record(),source_id="Double-FW/A:S1")
        q=case();q["groups"]=[];q["response"]="unavailable"
        with self.assertRaises(ValueError): f.score([q],[c],lambda query,k:["invented"])
if __name__=="__main__":unittest.main()
