"""Experimental bounded multi-stage retrieval, not evidence or answer adjudication.

Only the question and the verified review corpus affect ranking. No evaluation
anchors, answer values, expected repository names or model instructions enter
the retriever. The original fielded method remains the deployed default.
"""
from collections import Counter, defaultdict
import math
import re

import federated as f

VERSION = "1.0.0"
METHODS = ("clause_fusion", "clause_domain_fusion", "clause_source_fusion", "conservative_clause")
MAX_PARTS = 4
MAX_QUERY = 1500
MAX_RANK = 120


def parts(query):
    """Literal clause candidates; not an interpretation of user intent.

    Splitting is deliberately conservative and retains the full question.
    No generated synonyms, inferred needs, or dropped constraints are approved
    by this function. Empty/short fragments are not searched separately.
    """
    if not isinstance(query, str) or not 0 < len(query) <= MAX_QUERY or not f.v2.tokens(query):
        raise ValueError("Expected bounded nonempty question")
    result = []
    for piece in re.split(r"[?;\n]|,|\b(?:and|but|versus|instead of|without|while|with)\b",
                          query, flags=re.IGNORECASE):
        piece = piece.strip(" .:\t")
        if len(set(f.v2.tokens(piece))) >= 2 and piece != query and piece not in result:
            result.append(piece)
    return result[:MAX_PARTS]


class MultiStage:
    """Rank full question and literal components, then promote complementary
    source candidates with bounded soft penalties. Never pad with zero-score hits.
    """
    def __init__(self, chunks, profiles):
        self.by_id = {c["chunk_id"]: c for c in chunks}
        by_repo = defaultdict(list)
        by_source = defaultdict(list)
        for c in chunks:
            by_repo[c["source_repository"]].append(c)
            by_source[c["source_id"]].append(c)
        if not chunks or len(self.by_id) != len(chunks) or set(by_repo) != set(profiles):
            raise ValueError("Expected unique verified chunks and matching domain profiles")
        self.fielded = f.v2.FieldedLexical(chunks)
        self.router = f.BM25([{"chunk_id": repo, "search_text": profiles[repo]} for repo in sorted(profiles)])
        self.local = {r: f.v2.FieldedLexical(cs) for r, cs in by_repo.items()}
        # Represent each source once through its existing title/heading structure.
        self.source_context = f.BM25([
            {"chunk_id": sid, "search_text": f.v2.normalise_query(" ".join(dict.fromkeys(
                label for c in rows for label in [c["title"], *c["heading_path"]])))}
            for sid, rows in sorted(by_source.items())])

    def stage(self, query):
        qs = [query, *parts(query)]
        global_ranks = [self.fielded.retrieve(q, MAX_RANK) for q in qs]
        local_ranks, source_ranks = [], []
        for q in qs:
            # A repository/profile is a retrieval clue, not a permission grant.
            local_ranks.append([(self.local[r].retrieve(q, 20), rank)
                                for rank, r in enumerate(self.router.retrieve(q, 4), 1)])
            shortlist = self.source_context.retrieve(f.v2.normalise_query(q), 10)
            by_source = {}
            for cid in global_ranks[len(source_ranks)]:
                by_source.setdefault(self.by_id[cid]["source_id"], cid)
            source_ranks.append([by_source[sid] for sid in shortlist if sid in by_source])
        return global_ranks, local_ranks, source_ranks

    def rank(self, staged, k, method):
        if method not in METHODS or type(k) is not int or not 1 <= k <= 20:
            raise ValueError("Unknown experimental method or invalid result limit")
        global_ranks, local_ranks, source_ranks = staged
        scores = defaultdict(float)
        def fuse(ranking, weight):
            for rank, cid in enumerate(ranking, 1):
                scores[cid] += weight / (20 + rank)
        fuse(global_ranks[0], 1.0)
        for ranking in global_ranks[1:]:
            fuse(ranking, .12 if method == "conservative_clause" else .55)
        if method != "clause_fusion":
            for i, rankings in enumerate(local_ranks):
                for ranking, rank in rankings:
                    weight = .45 if i == 0 else (.08 if method == "conservative_clause" else .30)
                    fuse(ranking, weight / math.sqrt(rank))
        if method == "clause_source_fusion":
            for ranking in source_ranks:
                fuse(ranking, .40)
        sources, repos = Counter(), Counter()
        result = []
        while scores and len(result) < k:
            def adjusted(cid):
                c = self.by_id[cid]
                a, b = (.05, .02) if method == "conservative_clause" else (.15, .05)
                return scores[cid] / (1 + a * sources[c["source_id"]] + b * repos[c["source_repository"]])
            best = min(scores, key=lambda c: (-adjusted(c), c))
            result.append(best)
            c = self.by_id[best]
            sources[c["source_id"]] += 1
            repos[c["source_repository"]] += 1
            del scores[best]
        return result

    def retrieve(self, query, k, method):
        return self.rank(self.stage(query), k, method)
