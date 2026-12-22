# Batch 3: complementary retrieval trial

Status: experimental, review only. Measured 22 December 2026 with the unchanged 20-repository Git snapshot (557 sources, 8,532 passages). The existing 19- and 20-domain generation files, questions, profiles, ranking methods and floors are unchanged. The [new summary](complementary_results.json) records the exact lock, suite, profile and final method digests. The baseline fielded summary was reproduced from the pinned corpus, not copied as an assumed measurement. No model, participant, service, private repository, external document or generated answer was assessed.

## Method and development selection

The earlier comparison showed that finding relevant repositories was easier than finding all mandatory evidence passages. A new method was selected on development results: global fielded retrieval (top 120), at most four query-only domain-profile matches with local fielded retrieval (top 30 per domain), and reciprocal rank fusion. Full-query global weight is 1; local contribution is 0.45 divided by the square root of the domain rank; the rank denominator is 20 + rank. A small repeated-source and repository penalty (0.05 and 0.02 per previously selected hit) promotes complementary candidates without a hard quota. No query is handed an answer, gold repository or task route. Code was fixed before scoring the previously published challenge again; it is not a new blind holdout.

Development-only alternatives included broad whole-query/clause fusion, global fielded + original ranking, a mild mixed clause/local combination, fielded plus clauses and fielded with heavier diversity. The first broad experiment reduced mandatory-group recall@10 to 21.88% (from 31.25%), despite improving first-hit MRR. The final local-fielded variant was selected because it preserved recall@10 and complete@10, slightly improved recall and completeness@20, and improved repository and source completeness@10. A global fusion improved MRR but reduced group recall@20. Do not optimise on the published challenge.

## Like-for-like comparison

| Metric | Development fielded | Development candidate | Published challenge fielded | Published challenge candidate |
| --- | ---: | ---: | ---: | ---: |
| Required group recall@10 | 31.25% | 31.25% | 56.94% | 56.94% |
| Required group recall@20 | 40.10% | 40.63% | 61.11% | 61.11% |
| All required groups found@10 | 3.13% (1/32) | 3.13% (1/32) | 41.67% (5/12) | 41.67% (5/12) |
| All required groups found@20 | 6.25% (2/32) | 9.38% (3/32) | 41.67% (5/12) | 41.67% (5/12) |
| All required repositories reached@10 | 46.88% | 56.25% | 58.33% | 58.33% |
| All required source groups reached@10 | 12.50% | 15.63% | 50.00% | 50.00% |
| Mean reciprocal rank | 0.286506 | 0.293045 | 0.625000 | 0.579798 |

Unavailability cases (two in each split) are excluded from evidence retrieval metrics; there were zero explicit answer decisions. Known challenge distractor presence@10 was zero for both fielded methods, but this limited metric does not establish injection resistance or answer safety. Note the challenge MRR decline: relevant first passages were ranked lower on average. The candidate does **not** justify replacing the fielded default. It is a selectable experimental method for read-only review and future independent validation.

The remaining gap is substantial: at twenty hits, 29/32 development questions and 7/12 published challenge questions still lack at least one mandatory evidence group. Do not use retrieval alone to claim that a complete answer, legal assessment or testing workflow is supported. Query-specific evidence expansion and genuinely independent evaluation of answers, authority and missing qualifications remain necessary. The route/locator checks test interface consistency, not language-model adherence.

## Reproduce

From this directory, with the locked clones and development requirements:

```sh
python federated.py --repos /path/to/pinned-public-clones --check-floor
python evaluate_complementary.py --repos /path/to/pinned-public-clones --check-floor
python validate_navigation.py --repos /path/to/pinned-public-clones
python -m unittest discover -s tests
```

The new development floors protect measured recall and repository completeness; the runner also checks that the saved candidate summary exactly reproduces for the same pinned inputs. Do not interpret floors as adoption thresholds. Use the response schema and scoped navigation described in the [integration guide](../../integration/CROSS_REPOSITORY_RETRIEVAL.md). No raw excerpts, evaluator answer values, operational records or additional corpus are published by this experiment.
