#!/usr/bin/env python3
"""Frozen exploratory document-to-passage retrieval comparison; review only."""
import argparse
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path

import federated as f

DOC_LIMIT = 10
RRF_OFFSET = 20
METHODS = ("document_first", "document_global_blend")


def fuse(rankings):
    scores = defaultdict(float)
    for ranked, weight in rankings:
        for rank, key in enumerate(dict.fromkeys(ranked), 1):
            scores[key] += weight / (RRF_OFFSET + rank)
    return sorted(scores, key=lambda key: (-scores[key], key))


class DocumentTrial:
    """Query-only ranking. Source IDs are already scoped by the locked loader.

    Rank documents from aggregate text, distinct headings/title/path, and the
    best passage of each document. Within selected documents use the unchanged
    fielded passage order. Alternate documents before repeating a document.
    Compare against a balanced interleave with the global passage ranking.
    """
    def __init__(self, chunks):
        if not chunks or len({c["chunk_id"] for c in chunks}) != len(chunks):
            raise ValueError("Empty corpus or duplicate chunk IDs")
        self.by_id = {c["chunk_id"]: c for c in chunks}
        groups = defaultdict(list)
        for c in chunks:
            if not c["source_id"].startswith(c["source_repository"] + ":"):
                raise ValueError("Expected repository-scoped source ID")
            groups[c["source_id"]].append(c)
        body, context = [], []
        for sid, records in sorted(groups.items()):
            if len({(c["source_repository"], c["source_path"]) for c in records}) != 1:
                raise ValueError("Source identity collision")
            records.sort(key=lambda c: (c["line_start"], c["line_end"], c["chunk_id"]))
            # Repeated overlapping spans are not independent evidence. Exact
            # duplicated text/heading paths contribute only once to these indexes.
            body.append({"chunk_id": sid, "search_text": f.v2.normalise_query(
                "\n".join(dict.fromkeys(c["text"] for c in records)))})
            headings = dict.fromkeys(" / ".join(c["heading_path"]) for c in records)
            labels = dict.fromkeys(c["title"] for c in records)
            context.append({"chunk_id": sid, "search_text": f.v2.normalise_query(
                " ".join([records[0]["source_path"], *labels, *headings]))})
        self.documents = len(groups)
        self.body = f.BM25(body)
        self.context = f.BM25(context)
        self.global_engine = f.v2.FieldedLexical(chunks)

    @lru_cache(maxsize=128)
    def plan(self, query):
        global_rank = self.global_engine.retrieve(query, len(self.by_id))
        q = f.v2.normalise_query(query)
        best_passage_documents = list(dict.fromkeys(self.by_id[c]["source_id"] for c in global_rank))
        docs = fuse(((self.body.retrieve(q, self.documents), 1.0),
                     (self.context.retrieve(q, self.documents), 0.65),
                     (best_passage_documents, 1.0)))[:DOC_LIMIT]
        local = defaultdict(list)
        for cid in global_rank:
            sid = self.by_id[cid]["source_id"]
            if sid in docs:
                local[sid].append(cid)
        # A fixed document shortlist; no gold anchors or expected domains
        # participate in selection or ranking.
        doc_first = []
        for depth in range(max((len(local[sid]) for sid in docs), default=0)):
            doc_first.extend(local[sid][depth] for sid in docs if depth < len(local[sid]))
        # Global fallback for sparse matches; never create a synthetic passage.
        doc_first = list(dict.fromkeys(doc_first + global_rank))
        blend = []
        seen = set()
        for i in range(max(len(doc_first), len(global_rank))):
            for ranking in (doc_first, global_rank):
                if i < len(ranking) and ranking[i] not in seen:
                    seen.add(ranking[i])
                    blend.append(ranking[i])
        return {"documents": docs, "document_first": doc_first,
                "document_global_blend": blend, "global": global_rank}

    def retrieve(self, method, query, k):
        if method not in METHODS or k < 0:
            raise ValueError("Unknown method or invalid k")
        return self.plan(query)[method][:k]


def diagnostics(cases, rows, chunks, engine):
    """Gold evidence is used only after ranking, to locate selection failures."""
    by_id = {c["chunk_id"]: c for c in chunks}
    for case, row in zip(cases, rows):
        docs = engine.plan(case["question"])["documents"]
        row["shortlisted_sources"] = docs
        if not case["groups"]:
            continue
        groups = [set().union(*(f.v2.resolve(a, chunks) for a in g["alternatives"]))
                  for g in case["groups"]]
        selected = set(docs)
        in_docs = [{by_id[c]["source_id"] for c in group} & selected for group in groups]
        row["shortlisted_source_group_recall@10"] = sum(bool(g) for g in in_docs) / len(groups)
        row["shortlisted_source_complete@10"] = int(all(in_docs))
        missing = [i for i, g in enumerate(groups) if not g.intersection(row["ranked"][:20])]
        row["missing_group_diagnostics_at_20"] = [
            {"group": case["groups"][i]["id"],
             "shortlist_status": "document_selected_passage_missing" if in_docs[i] else "expected_document_not_shortlisted"}
            for i in missing]
    return rows


def run(chunks, generation_dir=f.HERE):
    suites = f.load_suites(chunks, generation_dir)
    engine = DocumentTrial(chunks)
    report = {"trial_version": "1.0.0", "experimental": True, "document_limit": DOC_LIMIT,
              "rrf_offset": RRF_OFFSET,
              "lock_sha256": f.digest((generation_dir / "corpus_lock.json").read_bytes()),
              "suite_sha256": {n: f.digest((generation_dir / (n + ".json")).read_bytes()) for n in suites},
              "engines": {}}
    for method in METHODS:
        report["engines"][method] = {}
        for split, cases in suites.items():
            rows = f.score(cases, chunks, lambda query, k: engine.retrieve(method, query, k))
            diagnostics(cases, rows, chunks, engine)
            summary = f.summary(rows)
            for metric in ("shortlisted_source_group_recall@10", "shortlisted_source_complete@10"):
                valid = [r[metric] for r in rows if metric in r]
                summary[metric] = round(sum(valid) / len(valid), 6) if valid else None
            report["engines"][method][split] = {"summary": summary, "rows": rows}
            print(method, split, "document shortlist complete@10", summary["shortlisted_source_complete@10"],
                  "source complete@20", summary["source_complete@20"],
                  "complete@20", summary["complete@20"], flush=True)
    return report


def compact(report):
    """Deterministic checked-in observations; full ranking traces remain runtime output."""
    out = {k: v for k, v in report.items() if k != "engines"}
    out["engines"] = {}
    for name, splits in report["engines"].items():
        out["engines"][name] = {}
        for split, data in splits.items():
            rows = data["rows"]
            out["engines"][name][split] = {
                "summary": data["summary"],
                "questions": [
                    {k: row[k] for k in ("id", "shortlisted_sources", "shortlisted_source_complete@10",
                                          "source_complete@20", "complete@20",
                                          "missing_group_diagnostics_at_20") if k in row}
                    for row in rows]}
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repos", type=Path, required=True)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--json", type=Path, required=True)
    p.add_argument("--check-recorded", action="store_true", help="Reproduce the recorded trial, not a production gate")
    args = p.parse_args()
    lock = json.loads((f.HERE / "corpus_lock.json").read_text())
    if args.fetch:
        f.local_clones(lock, args.repos)
    chunks = f.load_corpus(lock, args.repos)
    report = run(chunks)
    if args.check_recorded:
        expected = json.loads((f.HERE / "document_trial_results.json").read_text())
        if compact(report) != expected:
            raise SystemExit("Document trial does not reproduce recorded observations")
    args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
