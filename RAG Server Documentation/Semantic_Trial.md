# Semantic retrieval trial

Status: **experimental, review-only**. This is an additional comparison, not a replacement for [evaluation v2](Evaluation_V2.md), its lexical regression floors, or the [answer governance](RAG_Answer_Governance.md).

## Run locally

From this package directory in a Python 3.12 environment:

```sh
python -m pip install -r requirements.txt
python -m pip install -r requirements-semantic.txt
python fetch_semantic_models.py --models /tmp/double-fw-models
python semantic_trial.py --models /tmp/double-fw-models --json /tmp/semantic-results.json --threads 3
```

Choose a local model directory appropriate to your system. The explicit fetch step uses curl to download public pinned artefacts (approximately 215 MB of weights plus configuration files). File hashes are verified before use. Inference uses local ONNX Runtime CPU execution, with no repository content or query sent to a model service. Model weights are not committed or fetched by ordinary CI. Check the model cards and applicable terms before redistribution or operational use.

## Comparison contract

- Models: [MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) (mean pooling) and [BGE-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) (CLS pooling and its retrieval-specific query prefix). [Manifest](semantic_model_manifest.json) pins revisions and file SHA-256 hashes.
- Identical review corpus, original chunk IDs, search text, questions, v2 evidence labels and split membership for both dense engines and three existing lexical baselines.
- Both models use 256 tokens including special tokens. Document windows overlap by 32 tokens; rank original chunks by maximum cosine similarity across their windows. This avoids silent tail truncation or repeated chunk IDs. Longer chunks may benefit from having more windows; BGE's longer native context is deliberately not exercised. Queries exceeding the budget fail explicitly.
- For each model, compare dense ranking alone and equal-weight reciprocal rank fusion with BM25 (constant 20, full rankings). Fixed settings, no parameter search or challenge-set tuning.
- Full local JSON records corpus, question and manifest hashes, runtime, per-query ranked chunk IDs, metrics and failures. The checked-in summary records the observed aggregates and failures; software and CPU differences can change near-tied ranks.
- Keep public development and public challenge results separate. Neither is a genuinely blind independent test. There are 49 development and 12 challenge evidence-bearing questions, alongside 3 and 2 unavailable cases respectively. Retrieval metrics exclude unavailable cases; neither dense nor lexical rankers make an abstention decision.

## Interpretation and next steps

Use complete evidence at five and consistency across question families as the primary diagnostics. First-hit scores alone can conceal missing caveats, multiple required passages or inconsistent paraphrase retrieval. Inspect failures and add independently judged relevant passages and distractors before changing chunk boundaries or ranking. Existing evidence labels are incomplete relevance judgements, not proof that every unjudged result is irrelevant.

The trial does not test answer generation, citations, abstention, latency under service load, user outcomes, accessibility conformance or cross-repository retrieval. Pretrained model exposure to public material is unknown. A better aggregate is not sufficient to approve production ingestion. Keep the lexical baseline and evaluate any proposed changes on a newly held-out independently reviewed set.
