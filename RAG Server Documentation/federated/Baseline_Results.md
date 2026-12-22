# 20-repository federated benchmark — observed results

**Experimental, review only.** Twenty December 2026. Nineteen previously merged exports plus the Little Book alignment review commit: 557 selected source documents, 8,532 passages, 48 questions (34 development, 14 published challenge; 32/12 evidence-bearing). All provenance and exact spans verified. No model, live service, private or external linked source imported. The original [19-repository generation](baseline_19/README.md) remains unchanged. New questions and domain profile were fixed before scoring; ranking code/settings did not change.

| Method | Dev repo complete@10 | Dev group recall@10 | Dev complete@20 | Challenge repo complete@10 | Challenge group recall@10 | Challenge complete@20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| pooled bm25 | 46.88% | 24.48% | 0.00% | 41.67% | 45.83% | 33.33% |
| fielded lexical | 46.88% | 31.25% | 6.25% | 58.33% | 56.94% | 41.67% |
| repo diversified | 59.38% | 21.35% | 0.00% | 50.00% | 41.67% | 25.00% |
| routed lexical | 65.62% | 23.96% | 3.12% | 66.67% | 41.67% | 33.33% |

Fielded lexical recovered every mandatory group for 1/32 development cases at k=10 and 2/32 at k=20, and 5/12 challenge cases at k=20. Routed lexical covered all required repositories for 21/32 development cases at k=10, but complete evidence for only 1/32 at k=20. This does not establish answer quality or production readiness.

## Like-for-like comparison

On the unchanged 42 questions, adding the Little Book leaves development mean group recall@10 unchanged for all four methods. Repository completeness@10 falls from 46.43% to 42.86% for pooled BM25, 46.43% to 39.29% for fielded lexical, 57.14% to 53.57% for diversified, and is unchanged at 60.71% for routed. Routed challenge group recall@10 falls from 48.33% to 45%, complete@20 from 40% to 30%. Other original challenge group recall@10 and complete@20 are unchanged. This is a genuine domain-addition sensitivity, not evidence of a model improvement. See the [historical comparison](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing-/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/federated/comparison_19_to_20.json) for the full same-question and added-question metrics.

Of the six new Little Book questions, fielded lexical finds both required passages for two of four development questions at k=20 and one of two challenge questions. The alternative wording of the participation question remains incomplete across all methods. Culture and programme ownership, maturity/business-case evidence and meaningful participation still need stronger retrieval.

## Assurance and next steps

The 17 federated unit tests include an invariant that the previous lock entries and all 42 questions remain unchanged. The old floors remain under baseline_19; the new generation has separately measured floors, not acceptance thresholds. The PR is a review snapshot: merge Little Book PR #21 first preserving its pinned commit or re-pin to the merged export, rerun and verify ancestry before deleting the branch. The original AAET checks remain separate. No explicit answer decision, abstention, access, citation support, human outcome or production validation was measured. The questions are authored initial judgements, not exhaustive relevance or statistically representative evidence.

Next: independently reviewed relevance and unseen holdout; improve domain-to-document retrieval, then compare hybrid and semantic methods and bounded decomposition with exact source citations. Evaluate real answers separately for synthesis, uncertainty, conflicts and evidence/authority boundaries.
