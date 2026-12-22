# Federated document-level retrieval trial

**Experimental; review-only. Not a deployment decision.** 21 December 2026.

## Method

The 20-repository immutable lock (557 documents, 8,532 passages), 34 development
and 14 published challenge questions, evidence judgements, and four existing
lexical baselines have not changed. There are 32 evidence-bearing development
and 12 evidence-bearing challenge questions. No-answer cases have no expected
retrieval evidence; neither engine makes an answer/abstention decision.

The two exploratory methods were fixed before scoring:

- Document-first: construct one aggregate lexical body and one contextual
  index per repository-scoped source. Combine their ranked results and best
  passage-per-document rank using reciprocal rank fusion (offset 20; weights
  1, 0.65, 1). Select up to 10 positive-ranked source documents. Rank original
  passages with the unchanged fielded engine, distribute across the shortlist
  one passage per document before the next, and fall back to global results
  if the shortlist is exhausted.
- Document/global blend: interleave document-first and original fielded
  passage results, deduplicating scoped passage IDs, and take the requested
  number of results.

Neither method receives the gold evidence, expected repository, source IDs or
evaluation family as input. They use query text and the locked corpus only.
Source aggregation is a search representation, not an additional evidence
record. Final evidence remains the original scoped passage IDs.

## Observed comparison

Each percentage is a measure on the same fixed set and cutoff. Complete source
coverage means at least one retrieved passage from every expected source
document; complete evidence requires one passage from **every** mandatory group.

| Method | Development sources complete@20 | Development evidence complete@20 | Challenge sources complete@20 | Challenge evidence complete@20 |
| --- | ---: | ---: | ---: | ---: |
| Pooled BM25 | 25.00% | 0.00% | 41.67% | 33.33% |
| Fielded lexical | 21.88% | 6.25% | 50.00% | 41.67% |
| Repository diversified | 25.00% | 0.00% | 33.33% | 25.00% |
| Domain-routed lexical | 21.88% | 3.12% | 50.00% | 33.33% |
| Document-first | 28.12% | 0.00% | 58.33% | 41.67% |
| Document/global blend | 28.12% | 6.25% | 58.33% | 41.67% |

The document shortlist contains all required source documents for 9/32
development and 7/12 challenge questions. This is distinct from the passage
results. The document/global blend matches the best old complete-evidence
results (2/32 and 5/12) without improving them. Its average group recall@20
is 39.06% development and 61.11% challenge, compared with 40.10% and
61.11% for fielded lexical. Keep the existing lexical baseline.

### Missing evidence groups (not unique questions)

| Method/split | Expected document not shortlisted | Document shortlisted, passage still missing |
| --- | ---: | ---: |
| Document-first development | 32 | 23 |
| Document-first challenge | 9 | 4 |
| Blend development | 32 | 16 |
| Blend challenge | 9 | 3 |

These are descriptive diagnostics of missing groups after top-20 retrieval,
not causal proofs. A global fallback may return a group from beyond the
shortlist. Related or equally valid passages may not be labelled in the
initial conservative evidence judgements. The published challenge set is
not an independent holdout.

## Reproduction and limitations

Run the existing federated benchmark first, then:

    python document_trial.py --repos /path/to/public-repository-clones --check-recorded --json /tmp/document-trial.json

The trial uses the original full-provenance Git loader. The local observation
was reproduced from the 47 connector-retrieved immutable shard files with
all locked SHA-256 corpus and shard hashes verified; CI additionally performs
the complete original Git-source provenance checks. The compact results retain
question IDs, shortlist, complete-source/evidence flags and missing group
diagnostics; the runtime report retains the ranked original passage IDs.

No embedding model, service, generated answer, live permissions, user
research or validation of outcome equivalence was exercised. These results
are exploratory observations; their reproducibility check is not a minimum
quality requirement. Next, obtain independently reviewed alternative
evidence anchors and unseen cases, then compare semantic/hybrid document
and passage retrieval and evaluate answer synthesis separately.
