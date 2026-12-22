# Evaluation v2 measured results

66 authored cases: 52 development, 14 published challenge (49 and 12 with expected evidence; 3 and 2 unavailable). V1 tests remain intact. These are task-specific preliminary judgements, not independent or participant evaluations.

Rerun on 22 December 2026 following catalogue consolidation. No change to the question sets, evidence groups or regression floors.

Corpus SHA-256: 28bae1a044420908d9a9aa2c6a61fa82fb03db5c1bae4c69680fdde744f99129

| Engine | Set | Hit @5 | Evidence recall @5 | Complete @5 | MRR |
| --- | --- | ---: | ---: | ---: | ---: |
| bm25 | development | 83.7% | 79.6% | 75.5% | 0.725 |
| bm25 | challenge | 58.3% | 37.5% | 16.7% | 0.396 |
| fielded_lexical | development | 55.1% | 54.1% | 53.1% | 0.406 |
| fielded_lexical | challenge | 50.0% | 37.5% | 25.0% | 0.356 |
| lexical_fusion | development | 83.7% | 79.6% | 75.5% | 0.628 |
| lexical_fusion | challenge | 58.3% | 37.5% | 16.7% | 0.431 |

## Development category results

| Engine | Category | Evidence cases | Hit @5 | Complete @5 |
| --- | --- | ---: | ---: | ---: |
| bm25 | authority | 1 | 100.0% | 100.0% |
| bm25 | identifier | 8 | 100.0% | 100.0% |
| bm25 | intention | 8 | 87.5% | 87.5% |
| bm25 | multi_evidence | 10 | 60.0% | 20.0% |
| bm25 | practical | 20 | 90.0% | 90.0% |
| bm25 | qualification | 2 | 50.0% | 50.0% |
| fielded_lexical | authority | 1 | 100.0% | 100.0% |
| fielded_lexical | identifier | 8 | 100.0% | 100.0% |
| fielded_lexical | intention | 8 | 62.5% | 62.5% |
| fielded_lexical | multi_evidence | 10 | 30.0% | 20.0% |
| fielded_lexical | practical | 20 | 45.0% | 45.0% |
| fielded_lexical | qualification | 2 | 50.0% | 50.0% |
| lexical_fusion | authority | 1 | 100.0% | 100.0% |
| lexical_fusion | identifier | 8 | 100.0% | 100.0% |
| lexical_fusion | intention | 8 | 87.5% | 87.5% |
| lexical_fusion | multi_evidence | 10 | 60.0% | 20.0% |
| lexical_fusion | practical | 20 | 90.0% | 90.0% |
| lexical_fusion | qualification | 2 | 50.0% | 50.0% |

## Failure diagnostics (development)

| Engine | No expected source | Source found, passage missing | Mandatory evidence missing |
| --- | ---: | ---: | ---: |
| bm25 | 6 | 2 | 4 |
| fielded_lexical | 18 | 4 | 1 |
| lexical_fusion | 6 | 2 | 4 |

No adapter made an explicit answer or abstention decision. Answer behaviour, real semantic retrieval, runtime permissions and comparable human outcomes were not evaluated. The public challenge set has only 12 evidence cases; do not generalise percentages. Full per-question ranks, missing groups, dataset hash and breakdowns are available using the documented JSON output command. Compact machine-readable summaries and failure IDs are preserved in the [historical machine-readable results](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing-/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/eval_v2_results.json).
