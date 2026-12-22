# Semantic retrieval trial results — AAET---Agent-assisted-Accessibility-and-Experience-Testing-

Run: 20 December 2026. Local CPU inference using pinned pretrained model files, not simulated embeddings. [Trial protocol](Semantic_Trial.md) · [Machine-readable results](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing-/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/semantic_trial_results.json).

At the time of the trial, corpus and question hashes matched the then-current lexical baseline. The 22 December 2026 consolidation refreshed the AAET review corpus; this historical semantic trial has not been rerun on that new snapshot. No questions, evidence labels, chunks, regression floors or source selection were modified.

## Development

| Engine | Hit@5 | Evidence recall@5 | Complete@5 | MRR@10 | Paired complete@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BM25 | 83.7% | 79.6% | 75.5% | 0.725 | 57.9% |
| Fielded lexical | 55.1% | 54.1% | 53.1% | 0.406 | 26.3% |
| Lexical fusion | 83.7% | 79.6% | 75.5% | 0.628 | 57.9% |
| MiniLM | 51.0% | 48.0% | 44.9% | 0.334 | 21.1% |
| MiniLM + BM25 | 73.5% | 69.4% | 65.3% | 0.588 | 31.6% |
| BGE | 81.6% | 75.5% | 69.4% | 0.676 | 47.4% |
| BGE + BM25 | 89.8% | 83.7% | 77.6% | 0.765 | 63.2% |

49 evidence-bearing questions; 19 paired question families. 3 unavailable cases excluded from retrieval metrics.

Best lexical (BM25, Lexical fusion): 75.5% complete; best experimental (BGE + BM25): 77.6% complete. Difference: +2.0 percentage points. This is descriptive, not a significance test or model selection.

## Challenge

| Engine | Hit@5 | Evidence recall@5 | Complete@5 | MRR@10 | Paired complete@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BM25 | 58.3% | 37.5% | 16.7% | 0.396 | 0.0% |
| Fielded lexical | 50.0% | 37.5% | 25.0% | 0.314 | 0.0% |
| Lexical fusion | 58.3% | 37.5% | 16.7% | 0.431 | 0.0% |
| MiniLM | 50.0% | 37.5% | 25.0% | 0.336 | 0.0% |
| MiniLM + BM25 | 58.3% | 41.7% | 25.0% | 0.426 | 0.0% |
| BGE | 66.7% | 41.7% | 16.7% | 0.378 | 0.0% |
| BGE + BM25 | 66.7% | 41.7% | 16.7% | 0.465 | 0.0% |

12 evidence-bearing questions; 5 paired question families. 2 unavailable cases excluded from retrieval metrics.

Best lexical (Fielded lexical): 25.0% complete; best experimental (MiniLM, MiniLM + BM25): 25.0% complete. Difference: +0.0 percentage points. This is descriptive, not a significance test or model selection.

## Decision

Retain lexical regression gates and review-only status. Compare failure IDs and independently review missing/alternative evidence before tuning. Challenge results are small and public; do not select a production system from these scores. No answer generation or abstention was evaluated.
