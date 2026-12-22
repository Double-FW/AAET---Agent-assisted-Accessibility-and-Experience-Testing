# Batch 5 — multi-stage retrieval and evidence assurance

Status: experimental review only. Measured on the same 20-repository pinned public snapshot (8,532 passages, 557 sources). Existing locks, questions, anchors, ranking methods, recorded results and floors are unchanged. The challenge has been published previously; it is not an independent holdout. No commercial model, actual service, participant, user outcome, or generated answer was evaluated.

## What changed

- `multistage.py`: retain the full question, then search up to four literal clauses and fuse rankings. A short clause is a search hint, not a new instruction or an interpretation of all qualifications. Global retrieval is always present. Domain profiles and document context may guide retrieval but cannot grant permissions. Result limits, soft diversity and stable ties are fixed.
- `evidence_assurance.py`: independently specified subquestions can be searched within a trusted operator's explicit domain scope. Return per-requirement candidate locators, including no-match results; a candidate is **not** evidence sufficiency.
- The separate extractive reviewer checks whether a structured draft contains complete, unaltered source passages with exact citation identity, from independently reviewed permitted groups. It reports gaps and inconsistencies, not semantic approval or actual answerability. See [the review workflow](../../integration/EVIDENCE_ASSURANCE.md).
- `evaluate_multistage.py`: original fielded baseline must reproduce, and all development variants and the selected challenge comparison are recorded as aggregate metrics only. The previous complementary comparison remains separate and is reproduced by its existing validator.
- Existing discovery and the read-only review session accept the optional `conservative_clause` method. The established fielded lexical method remains the default.

## Measured development comparison

Development: 34 questions, 32 requiring evidence; two unavailable questions excluded from retrieval completeness. The four variants were tried on development only. Selection was based on improved complete recovery at 20, retaining recall at 10 as closely as practical, with no subsequent optimisation on the published challenge. This is a development selection, not a preregistered independent study.

| Method | Required-group recall@10 | Required-group recall@20 | Complete@10 | Complete@20 |
| --- | ---: | ---: | ---: | ---: |
| Original fielded | 31.25% | 40.10% | 1/32 | 2/32 |
| Batch 3 complementary | 31.25% | 40.63% | 1/32 | 3/32 |
| Clause fusion | 20.83% | 30.73% | 0/32 | 3/32 |
| Clause + domain | 26.56% | 37.50% | 2/32 | 3/32 |
| Clause + domain + source | 23.44% | 33.85% | 0/32 | 2/32 |
| Selected conservative clause | 30.73% | 43.23% | 1/32 | 4/32 |

The aggressive variants reduced required-group recall even when more repositories or sources appeared. The selected method doubled complete recovery at 20 against fielded (4 versus 2 questions) and marginally reduced recall at 10 by 0.52 percentage points. Development mean reciprocal rank improved from 0.286506 to 0.305186. However, 28 of 32 evidence-bearing development questions still lack at least one mandatory group at 20 hits.

## Published challenge (selected method only)

Fourteen questions, twelve requiring evidence. All three methods recovered all groups for 5/12 at both 10 and 20 hits; recall@10 remained 56.94%, recall@20 61.11%. Selected candidate MRR was 0.597854, compared with fielded 0.625000 and complementary 0.579798. Seven challenge questions still lacked a group. Known challenge distractor presence@10 was zero for all three; this limited measure is not security assurance.

There is **no justification for changing the default**. The experimental method remains available for authorised review. The measured development floors (recall@10, recall@20, complete@20) and reproducible aggregate report protect the experiment from unintended changes, not establish a deployment threshold. No ranking method issues an answer decision.

## Optional local latent semantic experiment

`latent_trial.py` fits TF-IDF and a 128-component (or smaller) truncated SVD representation to the authorised local review corpus, then combines positive cosine-ranked candidates with lexical ranking. This is corpus-fitted latent semantic analysis (LSA), not a pretrained encoder or semantic entailment check. It uses an explicit fixed seed and single-thread numerical execution for the comparison. Never save, share or expose a fitted index or source text; the optional output is aggregate development metrics only. No pretrained embedding model was downloaded or run against this federated snapshot. The original AAET pretrained trial is unchanged.

| Method | Required-group recall@10 | Required-group recall@20 | Complete@20 | MRR |
| --- | ---: | ---: | ---: | ---: |
| Latent hybrid weight 0.35 | 32.29% | 40.10% | 2/32 | 0.232630 |
| Latent hybrid weight 0.75 | 28.65% | 35.42% | 1/32 | 0.202366 |

The [aggregate development results](latent_development_results.json) record the numerical library versions and method fingerprint. The lighter hybrid slightly improved early recall but did not improve completeness and reduced MRR. The heavier variant performed worse. Neither was selected for challenge testing or added to the review interface. Numerical library/platform differences may affect rankings; this optional trial is separate from the dependency-light CI regression gate.

## Reproduce

From this directory with the approved full Git clones:

```sh
python -m unittest discover -s tests
python evaluate_multistage.py --repos /path/to/pinned-public-clones --check-recorded
python validate_assurance.py --repos /path/to/pinned-public-clones
python validate_integration.py --repos /path/to/pinned-public-clones
```

For the optional latent trial, use a separate compatible Python environment, install `requirements-latent.txt` and run `python evaluate_multistage.py --repos /path/to/pinned-public-clones --check-recorded --latent --json /tmp/latent-development.json`. The JSON destination must not exist; keep local reports outside the repository. Existing retrieval workflows also reproduce prior comparisons.

## What remains unverified

The synthetic controls challenge known correct, misleading, partial and unavailable evidence, altered quotations, identity collisions, unsupported claims, duplicate/extra claims and out-of-scope citations. The pinned-corpus smoke check tests only the mechanics of a structural fixture, not whether a passage answers a real question. Neither the benchmark nor the extractive checker is an independent semantic assessment of generated answers.

Before production, independently specify evidence needs and evaluate actual answers including acceptable alternative evidence, omitted qualifications, false confidence, contradiction and uncertainty. Collect genuinely unseen question families separately from candidate tuning. Test the real host and permissions; no MCP server, authorisation service or model deployment has been implemented.
