"""Optional local latent semantic/lexical comparison. No model or index export.

A corpus-fitted LSA experiment is not a pretrained embedding model. It learns
co-occurrence patterns from only the approved in-memory review corpus. It is
not a tool for answering questions, verifying authority, or semantic entailment.
"""
from collections import defaultdict
import math

import federated as f

VERSION = "1.0.0"


class LatentHybrid:
    def __init__(self, chunks):
        # Optional imports: ordinary review/test CI has no numerical dependency.
        from sklearn.decomposition import TruncatedSVD
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.preprocessing import normalize

        self.ids = [c["chunk_id"] for c in chunks]
        if not chunks or len(self.ids) != len(set(self.ids)):
            raise ValueError("Empty or duplicate corpus")
        self.fielded = f.v2.FieldedLexical(chunks)
        self.vectorizer = TfidfVectorizer(
            tokenizer=f.v2.tokens, token_pattern=None, lowercase=False,
            ngram_range=(1, 2), min_df=2, max_features=25000, sublinear_tf=True)
        rows = self.vectorizer.fit_transform([" ".join([c["title"], *c["heading_path"], c["text"]])
                                               for c in chunks])
        n = min(128, rows.shape[0] - 1, rows.shape[1] - 1)
        if n < 2:
            raise ValueError("Too little approved corpus vocabulary for latent trial")
        self.svd = TruncatedSVD(n_components=n, n_iter=7, random_state=0)
        self.vectors = normalize(self.svd.fit_transform(rows))

    def ranks(self, question, k=120):
        from sklearn.preprocessing import normalize
        if not isinstance(question, str) or not 0 < len(question) <= 1500 or not f.v2.tokens(question):
            raise ValueError("Invalid question")
        row = self.vectorizer.transform([question])
        lexical = self.fielded.retrieve(question, k)
        if row.nnz == 0:
            return lexical, []
        vector = normalize(self.svd.transform(row))[0]
        similarities = self.vectors @ vector
        ranked = sorted(((float(score), cid) for score, cid in zip(similarities, self.ids)
                         if math.isfinite(float(score)) and float(score) > 0),
                        key=lambda p: (-round(p[0], 10), p[1]))
        return lexical, [cid for _, cid in ranked[:k]]

    def retrieve(self, question, k, weight=.35):
        if type(k) is not int or not 1 <= k <= 20 or weight not in (.35, .75):
            raise ValueError("Invalid limit or trial weight")
        lexical, latent = self.ranks(question)
        scores = defaultdict(float)
        for ranking, w in ((lexical, 1), (latent, weight)):
            for rank, cid in enumerate(ranking, 1):
                scores[cid] += w / (20 + rank)
        return sorted(scores, key=lambda cid: (-scores[cid], cid))[:k]
