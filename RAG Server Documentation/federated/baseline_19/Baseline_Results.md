# Cross-repository benchmark — first observed results

**Experimental, review only.** Twenty December 2026. The nineteen programme repositories were confirmed public, checked out from their current main commits and passed their existing source-freshness commands. The immutable lock includes 539 source documents and 7,901 passages. All 7,901 passage spans and provenance were verified against the original Git sources. The AAET reference evaluator and row format are used with compound IDs. The earlier Little Book architecture exemplar is not in this federation. No private or external linked source was imported.

Thirty development questions (28 evidence-bearing), twelve published challenge questions (10 evidence-bearing), paired by intent. All 38 evidence-bearing questions require multiple passages in two or three domains. Four unavailable cases have absent synthetic reference IDs, not actual participant or service data.

| Method | Development repo complete@10 | Development group recall@10 | Development complete@20 | Challenge repo complete@10 | Challenge group recall@10 | Challenge complete@20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pooled BM25 | 46.43% | 24.40% | 0% | 40% | 45% | 30% |
| Fielded lexical | 46.43% | 28.57% | 0% | 60% | 58.33% | 40% |
| Repository diversified | 57.14% | 20.83% | 0% | 50% | 45% | 20% |
| Domain routed lexical | 60.71% | 22.02% | 3.57% | 70% | 48.33% | 40% |

All four methods retrieved complete evidence for zero development cases at k=10. At k=20, domain routing retrieved complete expected evidence for one of 28; fielded lexical retrieved all required evidence for four of ten challenge queries, tied with routed lexical. Domain routing improved repository coverage but not mean evidence-group recall over the fielded comparator. These findings do not support deployment. They distinguish domain discovery from the more difficult passage-selection problem. Source-complete@10 for the development set was between 3.57% and 7.14%, so simply expanding nearby passages cannot repair all failures: first discover the right documents. Raw ranking does not include companion expansion or independent verification of the final answer.

The primary initial evidence judgements are intentionally strict and incomplete rather than an exhaustive graded relevance register. Other appropriate passages may have been retrieved. Positive and negative annotations do not measure all acceptable or misleading content. Treat the findings as a directional baseline on this authored suite, not statistically representative precision, live model performance or a blind holdout. There were zero explicit answer/abstention decisions. Documentary legal examples are test cases about authority and verification, not new legal findings.

## Verified locally

- Nineteen current repository freshness commands passed before locking.
- All nineteen locked manifests, source pins, licence/dependency blobs, export hashes, sharded and unsharded records and exact evidence lines verified.
- 16 new federated tests passed, including stale/corrupt provenance, collision, non-public selection, invalid path, decoded shard, scope, source-vs-passage and unavailable decision cases.
- AAET's 23 existing RAG tests passed, original v1/v2 regression checks passed, and the existing verification, bridge and pilot 0.2 repeated synthetic-run checks passed.
- Four engines ran on both suites; the measured development floors preserve recall, repository coverage, source-group recall and reciprocal rank. Do not set a production acceptance threshold to these poor scores or lower passing floors without review.
- The workflow is proposed for PR/manual checks and clones the pinned public repositories only; no new dataset export, secret, server, deployment or live runtime action.

## Recommended improvement sequence

1. Independently judge the incomplete and apparently relevant passages, including alternative valid sources, scope and authority. Establish a fresh, controlled holdout before comparing models; keep paraphrases together and frozen.
2. Improve source selection within domains, e.g. heading-aware document retrievers and task-route-aware candidate generation using the actual source selection and routing data rather than only generic profiles.
3. Trial already documented local pretrained semantic encoders and hybrid retrieval across the federation, with measured context/token limits. Evaluate model-specific latency and cost separately. No model was downloaded or run in this benchmark.
4. Compare bounded query decomposition and targeted retrieval for each subtask, retaining global fallback and citation provenance; distinguish raw retrieval from companion/qualification expansion and test that expansion separately.
5. Add answer-level tests of multi-source synthesis, exact citation support, conflicts, genuine abstention/clarification, status, permission boundaries and misleading text. A retrieved draft, scenario or synthetic result cannot support actual legal, user or service outcomes. Run actual host and participant evidence studies when applicable.
