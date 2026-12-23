#!/usr/bin/env python3
"""Read immutable review exports from approved public Git repositories; never execute source code."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1]))
from aaet_repository import CURRENT, HISTORICAL, current_repository
import eval_v2 as v2
from eval_retrieval import BM25, norm

VERSION = "1.0.0"
KS = (1, 3, 5, 10, 20)
HEX = re.compile(r"[0-9a-f]{40}")
SHA = re.compile(r"[0-9a-f]{64}")
REPO = re.compile(r"Double-FW/[A-Za-z0-9_.-]+")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE)


def safe_path(path):
    if (not isinstance(path, str) or not path or path.startswith("/") or
        "\\" in path or any(part in ("", ".", "..") for part in path.split("/"))):
        raise ValueError(f"Invalid relative path {path!r}")
    return path


def read(repo, revision, path):
    if not HEX.fullmatch(revision):
        raise ValueError("Expected immutable Git commit")
    return git(repo, "show", revision + ":" + safe_path(path))


def git_blob(repo, revision, path):
    return git(repo, "rev-parse", "--verify", revision + ":" + safe_path(path)).decode().strip()


def snapshot_files(repo, entry):
    """Manifest and explicit shards only; older 1.1.0 exports have one JSONL."""
    rev, folder = entry["export_revision"], safe_path(entry["package_path"])
    get = lambda name: read(repo, rev, folder + "/" + safe_path(name))
    inventory_raw, manifest_raw = get("Source_Inventory.json"), get("chunk_manifest.json")
    inv, manifest = json.loads(inventory_raw), json.loads(manifest_raw)
    files = {"Source_Inventory.json": digest(inventory_raw), "chunk_manifest.json": digest(manifest_raw)}
    chunks, decoded = [], []
    specs = manifest.get("shards")
    if specs is None:
        specs = [{"path": "chunks.jsonl"}]
    elif not specs:
        raise ValueError("Empty shard manifest")
    seen = set()
    for shard in specs:
        name = safe_path(shard["path"])
        if "/" in name or name in seen or not (name == "chunks.jsonl" or re.fullmatch(r"chunks-\d+\.jsonl\.gz", name)):
            raise ValueError("Invalid shard path or duplicate")
        seen.add(name)
        raw = get(name)
        files[name] = digest(raw)
        body = gzip.decompress(raw) if name.endswith(".gz") else raw
        rows = [json.loads(line) for line in body.decode("utf-8").splitlines() if line.strip()]
        if name.endswith(".gz") and (digest(body) != shard["decoded_sha256"] or len(body) != shard["bytes"] or len(rows) != shard["records"]):
            raise ValueError("Decoded shard integrity mismatch")
        decoded.append(body)
        chunks.extend(rows)
    corpus_hash = digest(b"".join(decoded))
    if manifest.get("shards") and manifest.get("corpus_sha256") != corpus_hash:
        raise ValueError("Decoded corpus hash mismatch")
    return inv, manifest, chunks, files, corpus_hash


def validate_lock(lock):
    if lock.get("schema_version") != VERSION or lock.get("default_retrieval") is not False:
        raise ValueError("Review-only lock schema required")
    entries = lock["repositories"]
    names = [x["repository"] for x in entries]
    if not entries or len(set(names)) != len(names):
        raise ValueError("Empty or duplicate repositories")
    for x in entries:
        if not REPO.fullmatch(x["repository"]) or x["repository"].split("/")[1] in (".","..") or x["visibility"] != "public":
            raise ValueError("Only explicitly reviewed public Double FW repositories")
        safe_path(x["package_path"])
        if any(not HEX.fullmatch(x[k]) for k in ("export_revision", "source_revision")):
            raise ValueError("Non-immutable revision")
        if not SHA.fullmatch(x["corpus_sha256"]) or any(not SHA.fullmatch(v) for v in x["file_sha256"].values()):
            raise ValueError("Invalid digest")


def validate_records(entry, inv, manifest, chunks, source_lines):
    repo, rev = entry["repository"], entry["source_revision"]
    if any(x.get("source_repository") != repo or x.get("source_revision") != rev or x.get("schema_version") != "1.1.0" for x in (inv, manifest)):
        raise ValueError("Unsupported schema or snapshot identity")
    if manifest.get("review_only") is not True or manifest.get("default_retrieval") is not False:
        raise ValueError("Not a review-only corpus")
    sources = {s["id"]: s for s in inv["sources"]}
    if len(sources) != len(inv["sources"]) or len(set(s["path"] for s in sources.values())) != len(sources):
        raise ValueError("Duplicate source ID/path")
    if len(sources) != inv["source_count"] or len(sources) != manifest["source_count"] or len(sources) != entry["source_count"] or len(chunks) != manifest["chunk_count"] or len(chunks) != entry["chunk_count"]:
        raise ValueError("Manifest count mismatch")
    seen = set()
    observed_sources = set()
    out = []
    for c in chunks:
        if c["chunk_id"] in seen:
            raise ValueError("Duplicate chunk ID")
        seen.add(c["chunk_id"])
        s = sources.get(c["source_id"])
        if not s or c["source_repository"] != repo or c["source_revision"] != rev or c["source_path"] != s["path"] or c["source_blob"] != s["git_blob"] or c["selection_role"] != "review_only":
            raise ValueError("Chunk provenance or authority scope mismatch")
        for key in ("authority", "status", "approval_status", "licence", "heading_path", "search_text", "text", "structured_pointer"):
            if key not in c:
                raise ValueError("Missing evidence qualification " + key)
        a, b = c["line_start"], c["line_end"]
        lines = source_lines[s["path"]]
        if not (isinstance(a, int) and isinstance(b, int) and 1 <= a <= b <= len(lines)) or c["text"] != "\n".join(lines[a-1:b]):
            raise ValueError("Non-exact source span " + c["chunk_id"])
        if not c["chunk_id"].startswith(repo + ":"):
            raise ValueError("Unscoped chunk ID")
        observed_sources.add(c["source_id"])
        # Keep the raw ID for citation and a distinct compound ID for federated evaluation.
        out.append(dict(c, original_source_id=c["source_id"], source_id=repo + ":" + c["source_id"]))
    if observed_sources != set(sources):
        raise ValueError("Inventory source not represented in corpus")
    return out


def clone_path(root, repository):
    """Accept the renamed checkout or the old directory, but never both."""
    legacy = root / repository.split("/")[1]
    if repository != HISTORICAL:
        return legacy
    canonical = root / CURRENT.split("/")[1]
    if legacy.exists() and canonical.exists():
        raise ValueError("Ambiguous AAET clone: supply one verified checkout")
    return legacy if legacy.exists() else canonical


def load_corpus(lock, root):
    validate_lock(lock)
    result = []
    for entry in lock["repositories"]:
        name = entry["repository"].split("/")[1]
        repo = clone_path(root, entry["repository"])
        if not repo.is_dir():
            raise ValueError("Required repository clone missing: " + name)
        inv, manifest, chunks, files, corpus_hash = snapshot_files(repo, entry)
        if files != entry["file_sha256"] or corpus_hash != entry["corpus_sha256"]:
            raise ValueError("Export bytes differ from reviewed lock: " + name)
        rev, export = entry["source_revision"], entry["export_revision"]
        git(repo, "merge-base", "--is-ancestor", rev, export)
        pinned = dict(inv.get("dependency_blobs", {}))
        for s in inv["sources"]:
            path = safe_path(s["path"])
            if path in pinned:
                raise ValueError("Dependency duplicated as passage source")
            pinned[path] = s["git_blob"]
        pinned["LICENSE"] = inv["repository_licence_blob"]
        if manifest["repository_licence_blob"] != pinned["LICENSE"]:
            raise ValueError("Licence provenance mismatch")
        # Verify every selected source/dependency at its original revision and the export.
        # Git tree enumeration avoids thousands of subprocesses.
        def tree(r):
            rows = git(repo, "ls-tree", "-r", "-z", r).decode().split("\0")
            return {line.split("\t",1)[1]:line.split("\t",1)[0].split()[2] for line in rows if line}
        original, current = tree(rev), tree(export)
        for path, blob in pinned.items():
            if original.get(path) != blob or current.get(path) != blob:
                raise ValueError("Changed source or dependency: " + name + "/" + path)
        lines = {s["path"]: re.split(r"\r?\n", read(repo, rev, s["path"]).decode("utf-8")) for s in inv["sources"]}
        result.extend(validate_records(entry, inv, manifest, chunks, lines))
    if len({c["chunk_id"] for c in result}) != len(result):
        raise ValueError("Cross-repository chunk collision")
    return result


def local_clones(lock, root):
    """Explicit command only. Fixed public allowlist and no credentials required."""
    validate_lock(lock)
    root.mkdir(parents=True, exist_ok=True)
    for x in lock["repositories"]:
        repo = clone_path(root, x["repository"])
        if not repo.exists():
            subprocess.run(["git","clone","--no-checkout","https://github.com/"+current_repository(x["repository"])+".git",str(repo)],check=True)
        # An existing clone is never updated silently; fetch manually if necessary.
        git(repo, "cat-file", "-e", x["export_revision"] + "^{commit}")


class RepositoryDiversified:
    """Fixed soft rank penalty from repeated repositories, not a gold-aware router."""
    def __init__(self, chunks):
        self.bm25 = BM25(chunks)
        self.repo = {c["chunk_id"]: c["source_repository"] for c in chunks}
    def retrieve(self, query, k):
        candidates = self.bm25.retrieve(query, max(80, k))
        ranks = {cid: i+1 for i, cid in enumerate(candidates)}
        counts, ranked = Counter(), []
        while candidates and len(ranked) < k:
            best = min(candidates, key=lambda cid: (ranks[cid] * (1 + 0.6 * counts[self.repo[cid]]), ranks[cid]))
            candidates.remove(best)
            counts[self.repo[best]] += 1
            ranked.append(best)
        return ranked


class RoutedLexical:
    """Soft domain routing followed by local fielded retrieval and global fallback.

    Profiles describe each repository's remit independently of evidence labels.
    The first six positive domain matches are candidates, not access or authority
    decisions. Global fallback preserves relevant evidence outside those domains.
    """
    def __init__(self,chunks,profiles):
        by_repo=defaultdict(list)
        for x in chunks:by_repo[x["source_repository"]].append(x)
        if set(profiles)!=set(by_repo):raise ValueError("Domain profiles must match approved repositories")
        self.router=BM25([{"chunk_id":r,"search_text":profiles[r]} for r in sorted(profiles)])
        self.local={r:v2.FieldedLexical(cs) for r,cs in by_repo.items()}
        self.global_engine=v2.FieldedLexical(chunks)
    def retrieve(self,query,k):
        domains=self.router.retrieve(query,6)
        global_rank=self.global_engine.retrieve(query,max(k,30))
        ranks=[self.local[r].retrieve(query,max(k,10)) for r in domains]
        # Reserve alternate slots for the global engine, distribute the other
        # slots across relevant candidates without forcing absent domain hits.
        ranking=[]
        cursors=[0]*len(ranks)
        g=0
        def add(cid):
            if cid not in ranking:ranking.append(cid)
        while len(ranking)<k:
            before=len(ranking)
            while g<len(global_rank) and global_rank[g] in ranking:g+=1
            if g<len(global_rank):add(global_rank[g]);g+=1
            for i,local in enumerate(ranks):
                while cursors[i]<len(local) and local[cursors[i]] in ranking:cursors[i]+=1
                if cursors[i]<len(local) and len(ranking)<k:
                    add(local[cursors[i]]);cursors[i]+=1
            if len(ranking)==before:break
        return ranking[:k]


def load_suites(chunks, generation_dir=HERE):
    suites = {}
    for name in ("development","challenge"):
        spec = json.loads((generation_dir/f"{name}.json").read_text())
        if spec["schema_version"] != VERSION or spec["split"] != name:
            raise ValueError("Bad suite version/split")
        suites[name] = spec["questions"]
    v2.validate(suites, chunks)
    covered = set()
    corpus = norm("\n".join(c["text"] for c in chunks))
    for cases in suites.values():
        for q in cases:
            required = {a["source_id"].rsplit(":",1)[0] for g in q["groups"] for a in g["alternatives"]}
            if q["response"] == "unavailable":
                markers=re.findall(r"FED-[A-Z]{2}-\d{4}",q["question"])
                if not markers or any(norm(marker) in corpus for marker in markers):
                    raise ValueError("Unavailable case needs a verified absent synthetic marker")
            if q["response"] != "unavailable" and len(required) < 2:
                raise ValueError("Federated case requires at least two distinct repositories")
            covered.update(required)
    if covered != {x["source_repository"] for x in chunks}:
        raise ValueError("Not all approved domains represented in evidence")
    return suites


def score(cases, chunks, retrieve):
    """Additional repository coverage metrics; gold only used for scoring."""
    rows = v2.score(cases, chunks, retrieve, ks=KS)
    by_id = {x["chunk_id"]:x for x in chunks}
    for case, row in zip(cases, rows):
        groups = [set().union(*(v2.resolve(a,chunks) for a in g["alternatives"])) for g in case["groups"]]
        if not groups:
            continue
        # Each group in this suite belongs to exactly one domain. Multiple groups
        # in the same repository still require all separate passages for completeness.
        expected = [{by_id[c]["source_repository"] for c in group} for group in groups]
        if any(len(e)!=1 for e in expected):
            raise ValueError("Group must identify one owning domain")
        expected = set().union(*expected)
        for k in KS:
            top = set(row["ranked"][:k])
            present = {by_id[c]["source_repository"] for c in top}
            evidence = {by_id[c]["source_repository"] for c in set().union(*groups) & top}
            row[f"repo_recall@{k}"] = len(expected & present)/len(expected)
            row[f"repo_evidence_recall@{k}"] = len(expected & evidence)/len(expected)
            row[f"repo_complete@{k}"] = int(expected <= present)
            present_sources={by_id[c]["source_id"] for c in top}
            source_groups=[{by_id[c]["source_id"] for c in g} for g in groups]
            source_seen=[bool(g & present_sources) for g in source_groups]
            row[f"source_group_recall@{k}"]=sum(source_seen)/len(source_seen)
            row[f"source_complete@{k}"]=int(all(source_seen))
        row["expected_repositories"] = sorted(expected)
        row["missing_repositories_at_10"] = sorted(expected - {by_id[c]["source_repository"] for c in row["ranked"][:10]})
        row["missing_groups_at_10"] = [g["id"] for g,s in zip(case["groups"],groups) if not s.intersection(row["ranked"][:10])]
    return rows


def summary(rows):
    def avg(key):
        vals=[r[key] for r in rows if r.get(key) is not None]
        return round(sum(vals)/len(vals),6) if vals else None
    return {"questions":len(rows),"evidence_bearing":sum("rr" in x for x in rows),"explicit_decisions":sum(x["decision"] is not None for x in rows),
            "mrr":avg("rr"), **{f"{metric}@{k}":avg(f"{metric}@{k}") for k in KS for metric in
              ("hit","recall","complete","repo_recall","repo_evidence_recall","repo_complete","source_group_recall","source_complete","misleading")}}


def run(lock, root, output=None, check_floor=False, adapter=None, generation_dir=HERE):
    chunks = load_corpus(lock,root)
    suites = load_suites(chunks, generation_dir)
    engines = {"pooled_bm25":BM25(chunks).retrieve, "fielded_lexical":v2.FieldedLexical(chunks).retrieve,
               "repo_diversified":RepositoryDiversified(chunks).retrieve,
               "routed_lexical":RoutedLexical(chunks,json.loads((generation_dir/"domain_profiles.json").read_text())).retrieve}
    if adapter:
        from eval_retrieval import load_retriever
        engines["custom"] = load_retriever(adapter,chunks)
    report = {"schema_version":VERSION, "lock_sha256":digest((generation_dir/"corpus_lock.json").read_bytes()),
              "suite_sha256":{n:digest((generation_dir/f"{n}.json").read_bytes()) for n in suites},
              "domain_profiles_sha256":digest((generation_dir/"domain_profiles.json").read_bytes()),
              "repository_count":len(lock["repositories"]), "source_count":sum(x["source_count"] for x in lock["repositories"]),
              "chunk_count":len(chunks), "engines":{}}
    for engine,retrieve in engines.items():
        report["engines"][engine]={}
        for split,cases in suites.items():
            rows=score(cases,chunks,retrieve)
            # Keep trace IDs and missing groups, not copied source text.
            s=summary(rows)
            report["engines"][engine][split]={"summary":s,"rows":rows}
            print(engine,split,"complete@5",s["complete@5"],"complete@10",s["complete@10"],"repo evidence recall@10",s["repo_evidence_recall@10"],flush=True)
    if check_floor:
        floors=json.loads((generation_dir/"floors.json").read_text())
        for engine,metrics in floors.items():
            actual=report["engines"][engine]["development"]["summary"]
            for metric,floor in metrics.items():
                if actual[metric] is None or actual[metric] < floor:
                    raise SystemExit(f"Regression {engine} {metric}: {actual[metric]} below {floor}")
    if output:
        output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repos",type=Path,required=True,help="Directory containing named full Git clones")
    p.add_argument("--fetch",action="store_true",help="Clone missing explicitly listed public repos")
    p.add_argument("--validate-only",action="store_true")
    p.add_argument("--check-floor",action="store_true")
    p.add_argument("--json",type=Path)
    p.add_argument("--adapter",type=Path,help="Explicitly trusted local retriever")
    p.add_argument("--generation-dir",type=Path,default=HERE,help="Versioned lock, question suites, profiles, floors")
    args=p.parse_args()
    generation_dir=args.generation_dir
    lock=json.loads((generation_dir/"corpus_lock.json").read_text())
    if args.fetch:local_clones(lock,args.repos)
    if args.validate_only:
        chunks=load_corpus(lock,args.repos)
        load_suites(chunks, generation_dir)
        print(f"Validated {len(chunks)} records from {len(lock['repositories'])} repositories.")
    else: run(lock,args.repos,args.json,args.check_floor,args.adapter,generation_dir)

if __name__=="__main__":
    main()
