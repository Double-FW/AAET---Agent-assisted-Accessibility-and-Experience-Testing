# Cross-repository retrieval assurance

**Review only; not deployment approval.** This is the second federated generation covering all twenty Double FW RAG assurance packages. It runs locally against immutable Git exports, not a hosted search service. No corpus is copied into AAET or published as an additional dataset. No external linked documents, private repositories, personal information, models or live services are called.

## Quick start

Use Python 3.12 and Git. From this folder in a full AAET clone:

    python federated.py --repos /path/to/public-repository-clones --validate-only
    python federated.py --repos /path/to/public-repository-clones --check-floor --json /tmp/federated-results.json
    python -m unittest discover -s tests

If the named public repositories are not cloned locally, explicitly use:

    python federated.py --repos /tmp/double-fw-review --fetch --check-floor

The fetch option clones only the listed public repositories, without checking out or running their code; existing clones must already contain the locked commits. No authentication secrets are expected or required. Read access to public GitHub is needed for the explicit clone step. The evaluator imports the existing AAET v2 lexical components, which use the Python standard library. The separate optional AAET embedding trial is not a dependency of this benchmark.

## Snapshot and authority

**Repository rename (23 December 2026):** clone and upstream-monitor URLs use the current AAET name without the trailing hyphen. Either the legacy or current directory name is accepted for the verified AAET clone (not both). The lock, frozen domain profiles, routes, chunks and evidence groups keep their original trailing-hyphen identity. See [scoped identity and alias behaviour](../../integration/CROSS_REPOSITORY_RETRIEVAL.md#keep-identifiers-scoped). No benchmark generation or retrieval ranking has changed.

[corpus_lock.json](corpus_lock.json) pins the exact export commit, original source commit, repository and package path, counts and SHA-256 fingerprints of inventory, manifest and all shard files for each of the twenty repositories. At lock creation, nineteen were confirmed public and current on their main branches; the twentieth was the public [Little Book alignment PR #21](https://github.com/Double-FW/The-Little-Book-of-Accessibility/pull/21) at its exact review commit. The unchanged source revision passed freshness checks. On 22 December 2026 PR #21 was confirmed merged and the pinned export reachable from main; its historical pin is unchanged. This does not re-check current freshness or visibility of the other domains. Other Double FW resources remain out of scope. The loader reads actual committed Git bytes, verifies shard decoded hashes, checks the original revision is an ancestor of the export, verifies selected/dependency/LICENCE blobs at both revisions, and compares all chunk spans against original source bytes (newline normalisation only). It accepts the 1.1.0 single-file and compressed-shard forms. Selection and authority must remain review-only. Individual repository freshness checks were run independently before the lock was created; this runner verifies the locked snapshot, not current remote freshness.

A source ID is namespaced as repository:source_id for this index. Preserve original_source_id, canonical_record_id, source_map or structured_pointer, exact source_revision, path, blob, line spans and metadata in citations. The same local record identifier can appear in different domains (AAET and Chatbots both have M01). A passed test in one domain must not be treated as an approval, implementation result or statutory requirement in another. Source status and approval are distinct; unknown stays unknown. Do not combine mirrored/derived text as independent corroboration. Original source selection and excerpt provenance remain authoritative. Never infer that retrieval grants an action, disclosure or permission. A real consumer must enforce access before retrieval and return; this corpus permits public, review-only records only.

## Evaluation design

Thirty-four development and fourteen published challenge questions, grouped into distinct intent families with two formulations per family. Every evidence-bearing case requires two or three complementary passages across repositories. Gold anchors use exact source repository and source ID, literal phrases, and when appropriate original identifier and declared status. Groups specify minimum expected evidence, not exhaustive judgements of every acceptable passage. Four unavailable cases have synthetic absent IDs; no human, service, actual payment or compliance evidence is presumed.

Score identical questions and corpus with these engines:

- pooled_bm25: original AAET lexical BM25 over all passages;
- fielded_lexical: existing AAET body, heading and exact-ID scoring;
- repo_diversified: fixed rank penalty when many results come from one repository;
- routed_lexical: query-only repository profile ranking, local fielded ranking in matching domains and a global fallback. The manually authored [domain profiles](domain_profiles.json) describe repository remits, not individual evidence answers or permissions. Up to six relevant domains are considered; no query is assigned its gold repository by the evaluation. This is an experimental soft routing approach, not a production recommendation.

In the first generation the first three were run on frozen questions before inspecting results, and the fourth implemented following development diagnosis. This second generation keeps those engines unchanged, adds a general Little Book domain profile and six new questions in three disjoint families before scoring. The previously published challenge portion is not a blind holdout. No further ranking changes were made after the final challenge run. Do not choose settings by optimising challenge results. Freeze a genuinely unseen independently judged set for any future comparison.

Measure at 1, 3, 5, 10 and 20: any hit, recall of required groups, complete evidence, repository coverage, source coverage, evidence per required domain, known distractor presence and reciprocal rank. Repository coverage can be complete while evidence coverage is incomplete. Source-group recall reports the correct documents, not necessarily the correct passages. A result from all domains is not sufficient for a correct answer. Known distractors may be useful context but would mislead if presented as observed or approved evidence. No-answer outcomes are excluded from retrieval metrics; ranking alone makes no decision.

[Baseline results](Baseline_Results.md) are a measured diagnostic, not thresholds authorising adoption. Floors guard against regressions in retrieved-group recall and repository coverage on development, not independent success. The full JSON output includes ranked IDs, metrics, missing groups and repository traces. The checked-in summary retains missing groups and summary outcomes; no corpus text is repeated.

## Operating a federated service

Do not treat this runner as a deployed API or MCP server. A consuming service needs its own approval and permission boundary, staged/atomic index generation and rollback. Use the task and actual person goal to identify domain roles; search relevant specialist sources and retain a global fallback. Expand controlling sections, dependencies, scenario verification and qualifications where necessary, but report that expansion separately from raw retrieval. Return original evidence spans with authority and revision, material conflicts and gaps. Only real owner decisions, current primary legal sources and actual host or human evidence can support the corresponding claims. Do not claim an unseen question, user satisfaction, compliance, injection resistance or access-control assurance from this ranking-only evaluation.

For lock refresh: review repository visibility and selected-source changes, run each repository's freshness/build/evaluation checks at the proposed merged export, generate new pins and hashes, resolve gold anchors and compare metrics, then submit an explicit PR. Never silently widen selection or overwrite an old lock. Retain earlier lock and benchmark evidence. A re-pinned corpus is a new experimental generation.

## Previous generation

The original 19-repository lock, questions, profiles, floors and links to archived observed results remain in [baseline_19](baseline_19/README.md). All 42 original questions are unchanged; the 20-repository run includes three new paired Little Book cross-domain families. To reproduce the original regression baseline, run from this directory: python federated.py --generation-dir baseline_19 --repos /path/to/clones --check-floor. The [comparison](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/federated/comparison_19_to_20.json) isolates the unchanged questions, because comparing changed denominators as if they were the same evaluation is misleading. New floors describe a new generation, not relaxed approval standards.

## Document-level retrieval trial

The separate [document retrieval trial](Document_Trial.md) compares document-first
selection and a balanced document/global passage interleave on the **unchanged**
20-repository lock and 48-question evaluation. It does not change any baseline
engine, floor, source, or expected group. Run it after the ordinary benchmark:

    python document_trial.py --repos /path/to/public-repository-clones --check-recorded --json /tmp/document-trial.json

The trial records both document-shortlist accuracy and passage retrieval accuracy.
A correct document alone does not satisfy an evidence group. The compact observed
results are versioned in `document_trial_results.json`; full scoped ranking and
diagnostic traces are emitted by the runner.

## Scoped review navigation and complementary retrieval

The [cross-repository integration guide](../../integration/CROSS_REPOSITORY_RETRIEVAL.md) describes the 13 explicit test-management task routes across all twenty reviewed domains, the local `discovery.py` search and exact scoped lookup, metadata-only response contract and permission boundaries. The new operation preserves collision ambiguity and source/commit/span identity; it does not generate answers or copy raw excerpts. Editorial task routes are suggestions, not rank filters, test equivalences or evidence of coverage. The current AAET test registry and management contracts remain separate from this historical corpus.

The [complementary lexical trial](Complementary_Results.md) records the measured comparison on the unchanged snapshot. Fielded lexical remains the default; the experimental candidate has a modest development improvement but no published-challenge completeness improvement and lower challenge MRR. Reproduce with `evaluate_complementary.py --repos <locked-clones> --check-floor` and verify actual metadata projections with `validate_navigation.py --repos <locked-clones>` (existing development requirements). The original baseline files and generation locks are unchanged.

## Final integration acceptance

Use the [final readiness guide](../../integration/FINAL_READINESS.md) for operator-owned review grants, strict versioned requests, scoped search/lookup and citation integrity checks. Verify the actual pinned corpus through `python validate_integration.py --repos /path/to/pinned-public-clones`; this checks the known identifier collision, permitted domains, citation tampering and no answer decision. It complements both experimental comparisons without changing the baseline, and does not exercise an MCP host or validate claim support.

## Multi-stage retrieval and evidence-support controls

[Measured results](Multistage_Results.md) compare literal clause/domain fusion against the unchanged baseline and complementary experiment. The selected `conservative_clause` candidate is available as an explicit experimental search method; the default remains fielded. The optional development-only latent semantic trial uses local numerical dependencies, not a downloaded model. Run `python evaluate_multistage.py --repos <locked-clones> --check-recorded` and `python validate_assurance.py --repos <locked-clones>`. The [evidence assurance workflow](../../integration/EVIDENCE_ASSURANCE.md) separates candidate searches for independently specified requirements from exact extractive claim checking over operator-approved groups. It emits metadata only, not semantic or completeness approval for a real answer. Do not ingest or publish approved evidence mappings, draft claims or raw sources. No server or additional remote tool is implemented.
