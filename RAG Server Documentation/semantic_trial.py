#!/usr/bin/env python3
"""Optional offline pretrained semantic trial. No runtime downloads or task decisions."""
import argparse
import hashlib
import json
import math
import platform
from collections import defaultdict
from pathlib import Path

from eval_retrieval import BM25, load_chunks
from eval_v2 import score, summary, validate

MAX_TOKENS = 256
OVERLAP = 32
BATCH_SIZE = 16
RRF_CONSTANT = 20


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def token_windows(ids, size=MAX_TOKENS - 2, overlap=OVERLAP):
    if size < 1 or not 0 <= overlap < size:
        raise ValueError("Invalid window size/overlap")
    if not ids:
        return [[]]
    result = []
    for start in range(0, len(ids), size-overlap):
        result.append(ids[start:start+size])
        if start+size >= len(ids):
            break
    return result


def fuse(rankings, k):
    """Equal reciprocal-rank fusion of full rankings, deterministic ties."""
    scores = defaultdict(float)
    for ranking in rankings:
        if len(ranking) != len(set(ranking)):
            raise ValueError("Duplicate chunk ID")
        for rank, cid in enumerate(ranking, 1):
            scores[cid] += 1 / (RRF_CONSTANT + rank)
    return sorted(scores, key=lambda cid: (-scores[cid], cid))[:k]


def rank_windows(ids, owners, similarities, k):
    """Max window similarity per original chunk, never duplicate IDs."""
    if len(owners) != len(similarities) or not owners or len(set(ids)) != len(ids):
        raise ValueError("Invalid window scores")
    scores = {}
    for owner, sim in zip(owners, similarities):
        sim = float(sim)
        if owner not in ids or not math.isfinite(sim):
            raise ValueError("Invalid owner or non-finite similarity")
        scores[owner] = max(sim, scores.get(owner, -math.inf))
    if set(scores) != set(ids):
        raise ValueError("A document has no representation")
    return sorted(scores, key=lambda cid: (-scores[cid], cid))[:k]


def verify_model(directory, spec):
    for name, expected in spec["files"].items():
        if digest(directory / name) != expected:
            raise ValueError(f"Model file hash mismatch: {name}")


class LocalEncoder:
    def __init__(self, directory, spec, threads):
        # Keep all optional imports local: regular CI never installs or downloads model weights.
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.np = np
        verify_model(directory, spec)
        self.spec = spec
        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.tokenizer.no_truncation()
        self.tokenizer.no_padding()
        self.cls = self.tokenizer.token_to_id("[CLS]")
        self.sep = self.tokenizer.token_to_id("[SEP]")
        self.pad = self.tokenizer.token_to_id("[PAD]")
        if None in (self.cls, self.sep, self.pad):
            raise ValueError("Expected BERT special tokens")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        opts.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(directory / "onnx/model.onnx"), sess_options=opts, providers=["CPUExecutionProvider"])
        self.inputs = {x.name for x in self.session.get_inputs()}
        if not {"input_ids", "attention_mask"} <= self.inputs or self.inputs - {"input_ids", "attention_mask", "token_type_ids"}:
            raise ValueError("Unsupported model inputs")

    def windows(self, text):
        return token_windows(self.tokenizer.encode(text, add_special_tokens=False).ids)

    def encode_windows(self, windows):
        np = self.np
        result = []
        for start in range(0, len(windows), BATCH_SIZE):
            batch = [[self.cls, *w, self.sep] for w in windows[start:start+BATCH_SIZE]]
            length = max(map(len, batch))
            ids = np.full((len(batch), length), self.pad, dtype=np.int64)
            mask = np.zeros_like(ids)
            for row, item in enumerate(batch):
                ids[row, :len(item)] = item
                mask[row, :len(item)] = 1
            feed = {"input_ids": ids, "attention_mask": mask}
            if "token_type_ids" in self.inputs:
                feed["token_type_ids"] = np.zeros_like(ids)
            vectors = self.session.run(["last_hidden_state"], feed)[0]
            if vectors.ndim != 3 or vectors.shape[:2] != ids.shape:
                raise ValueError("Unexpected token embedding shape")
            if self.spec["pooling"] == "mean":
                pooled = (vectors * mask[:, :, None]).sum(axis=1) / mask.sum(axis=1)[:, None]
            elif self.spec["pooling"] == "cls":
                pooled = vectors[:, 0, :]
            else:
                raise ValueError("Unknown pooling")
            norms = np.linalg.norm(pooled, axis=1, keepdims=True)
            if not np.isfinite(pooled).all() or (norms <= 0).any():
                raise ValueError("Invalid embedding")
            result.append((pooled / norms).astype(np.float32))
        return np.concatenate(result, axis=0)


class DenseRetriever:
    def __init__(self, chunks, encoder):
        self.encoder = encoder
        self.ids = [c["chunk_id"] for c in chunks]
        windows, self.owners = [], []
        for c in chunks:
            w = encoder.windows(c["search_text"])
            windows.extend(w)
            self.owners.extend([c["chunk_id"]] * len(w))
        self.vectors = encoder.encode_windows(windows)
        self.query_cache = {}
        self.window_count = len(windows)
        self.multi_window_chunks = sum(self.owners.count(cid) > 1 for cid in self.ids)

    def prepare_queries(self, queries):
        queries = sorted(set(queries))
        prefix = self.encoder.spec["query_prefix"]
        windows = [self.encoder.windows(prefix + q) for q in queries]
        if any(len(w) != 1 for w in windows):
            raise ValueError("Query exceeds the fixed token budget")
        encoded = self.encoder.encode_windows([w[0] for w in windows])
        self.query_cache.update(zip(queries, encoded))

    def retrieve(self, query, k):
        if query not in self.query_cache:
            self.prepare_queries([query])
        sim = self.vectors @ self.query_cache[query]
        return rank_windows(self.ids, self.owners, sim, k)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models", type=Path, required=True, help="Directory containing locally downloaded pinned models")
    p.add_argument("--json", type=Path, required=True)
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--package", type=Path, default=Path(__file__).parent)
    a = p.parse_args()
    if a.threads < 1:
        p.error("Positive threads required")
    import numpy
    import tokenizers
    import onnxruntime
    folder = a.package
    chunks = load_chunks(folder / "chunks.jsonl")
    datasets = {s: json.loads((folder / f"eval_v2_{s}.json").read_text())["questions"] for s in ("development", "challenge")}
    validate(datasets, chunks)
    model_specs = json.loads((folder / "semantic_model_manifest.json").read_text())
    report = {
        "trial_version":"1.0.0","corpus_sha256":digest(folder/"chunks.jsonl"),
        "dataset_sha256":{s:digest(folder/f"eval_v2_{s}.json") for s in datasets},
        "model_manifest_sha256":digest(folder/"semantic_model_manifest.json"),
        "runtime":{"python":platform.python_version(),"numpy":numpy.__version__,
                   "tokenizers":tokenizers.__version__,"onnxruntime":onnxruntime.__version__,
                   "provider":"CPUExecutionProvider","threads":a.threads},
        "settings":{"max_tokens":MAX_TOKENS,"overlap_document_tokens":OVERLAP,"batch_size":BATCH_SIZE,
                    "similarity":"cosine, max per original chunk","rrf_constant":RRF_CONSTANT,
                    "rrf_weights":[1,1],"text":"existing search_text","query":"unchanged except declared model prefix"},
        "engines":{}
    }
    lexical = BM25(chunks)
    n = len(chunks)
    for name,spec in model_specs.items():
        print(f"Encoding {name}: {n} chunks",flush=True)
        dense = DenseRetriever(chunks,LocalEncoder(a.models/name,spec,a.threads))
        dense.prepare_queries(q["question"] for qs in datasets.values() for q in qs)
        def hybrid(query,k):
            return fuse([lexical.retrieve(query,n),dense.retrieve(query,n)],k)
        for engine,retrieve in ((name,dense.retrieve),(name+"_bm25_rrf",hybrid)):
            report["engines"][engine]={"windows":dense.window_count,"multi_window_chunks":dense.multi_window_chunks,"splits":{}}
            for split,qs in datasets.items():
                rows=score(qs,chunks,retrieve)
                agg=summary(rows)
                report["engines"][engine]["splits"][split]={"summary":agg,"rows":rows}
                s=agg["all"]
                print(f"{engine} {split}: hit@5={s['hit@5']}, complete@5={s['complete@5']}, recall@5={s['recall@5']}, MRR={s['mrr']}, paired={agg['paired_complete_consistency_at_5']}",flush=True)
    a.json.write_text(json.dumps(report,indent=2)+"\n")


if __name__ == "__main__":
    main()
