"""Experimental fielded retrieval with soft, query-only domain evidence routing."""
from collections import Counter, defaultdict
import math

from federated import BM25, v2

VERSION = "1.0.0"


class ComplementaryLexical:
    """Global fielded retrieval plus a small local-domain contribution.

    This is a frozen ranking method, not an answer/coverage decision.
    It accepts no task labels, gold evidence, or expected repository identifiers.
    Domain profiles describe the remits of the approved repositories.
    """
    def __init__(self, chunks, profiles):
        self.chunks = {c["chunk_id"]: c for c in chunks}
        by_repo = defaultdict(list)
        for c in chunks:
            by_repo[c["source_repository"]].append(c)
        if not chunks or len(self.chunks) != len(chunks) or set(profiles) != set(by_repo):
            raise ValueError("Profiles must match unique verified corpus domains")
        self.fielded = v2.FieldedLexical(chunks)
        self.router = BM25([{"chunk_id": r, "search_text": profiles[r]} for r in sorted(profiles)])
        self.local = {r: v2.FieldedLexical(cs) for r, cs in by_repo.items()}

    def retrieve(self, query, k):
        scores = defaultdict(float)

        def fuse(ranking, weight):
            for rank, cid in enumerate(ranking, 1):
                scores[cid] += weight / (20 + rank)

        # The global fielded route is always present; the router never restricts it.
        fuse(self.fielded.retrieve(query, 120), 1)
        for rank, repo in enumerate(self.router.retrieve(query, 4), 1):
            fuse(self.local[repo].retrieve(query, 30), .45 / math.sqrt(rank))
        source_counts, repo_counts = Counter(), Counter()
        result = []
        while scores and len(result) < k:
            def adjusted(cid):
                c = self.chunks[cid]
                return scores[cid] / (1 + .05 * source_counts[c["source_id"]]
                                     + .02 * repo_counts[c["source_repository"]])
            best = min(scores, key=lambda cid: (-adjusted(cid), cid))
            c = self.chunks[best]
            result.append(best)
            source_counts[c["source_id"]] += 1
            repo_counts[c["source_repository"]] += 1
            del scores[best]
        return result
