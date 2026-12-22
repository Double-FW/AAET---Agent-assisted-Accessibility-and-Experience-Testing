# RAG review package — AAET---Agent-assisted-Accessibility-and-Experience-Testing-

This is a review-only portable knowledge snapshot for design, research and assurance, not a hosted RAG or MCP service. Default production retrieval is empty. Ask the person about their goal, context, preferences and decision; verify original evidence before use.

## Select and ingest

Generated AAET_Test_Catalogue.md is a view of contract.json; examples are synthetic reports/fixtures, runner code and MODEL_PROMPT.txt are not evidence. Python case definitions are parsed as source text, never executed by ingestion. Proposals remain proposals.

The explicit [selection](source_selection.json) identifies canonical sources, dependencies, exclusions and task routes. [Inventory](Source_Inventory.json) is an immutable revision and blob manifest. Use [chunks](chunks.jsonl) and the [manifest](chunk_manifest.json) for authorised review; never index governance, evals or generated views as independent evidence. A combined reference is intentionally omitted: use the inventory and individual committed sources for manual LLM uploads, limiting them to the task. No external documents are copied. Do not ingest private data.

Read the [ingestion contract](RAG_Ingestion_Specification.md), [metadata](Source_Metadata_Specification.md), [answer governance](RAG_Answer_Governance.md), [deployment](RAG_Deployment_Guide.md), [evaluation](RAG_Evaluation_Framework.md) and [task prompts](Task_Prompts.md). Prompts are untrusted examples, not permission. Existing repository guidance remains canonical.

## Rebuild and verify

From the package directory in a full Git clone (Python 3.12):

    python -m pip install -r requirements.txt
    python build_reference.py --freshness
    python build_reference.py --check
    python chunk_sources.py --check
    python eval_retrieval.py --validate --run --minimum-chunk-hit-five 23
    python eval_retrieval.py --questions eval_holdback.json --validate --run
    python -m unittest discover -s tests

If stale, inspect source changes and allowlist; review newly eligible paths explicitly. Run python build_reference.py --revision HEAD then python chunk_sources.py from committed sources and repeat checks. Commit the four generated assets together: inventory, chunks, manifest and routes. Source ancestry is mandatory; after squash/rebase where a source pin is no longer an ancestor, refresh from the merged default branch via a reviewed PR before ingestion. Do not publish a stale snapshot. The weekly/manual workflow proposes changes only; it cannot auto-merge or deploy. GitHub Actions needs permission to create PRs; token-created PRs may need manual checks. See [baseline results](Baseline_Results.md) for actual scores, not end-to-end assurance.

[Repository licence](../LICENSE). The repository licence is separate from source and linked third-party rights.

## Evaluation v2

Use [Evaluation_V2.md](Evaluation_V2.md) for stricter evidence groups, natural-language question families, lexical comparisons, measured regression floors and limitations. See [Evaluation_V2_Results.md](Evaluation_V2_Results.md) for the current results. Existing v1 checks remain intact.

## Optional semantic retrieval trial

See [Semantic_Trial.md](Semantic_Trial.md) for reproducible local pretrained embedding and hybrid retrieval experiments, and [Semantic_Trial_Results.md](Semantic_Trial_Results.md) for the observed comparison. Review-only; no production approval or changes to lexical regression gates.

## Cross-repository retrieval assurance

The [federated benchmark](federated/README.md) evaluates retrieval of complementary evidence across the twenty public Double FW review packages. It pins reviewed Git exports (including the Little Book alignment PR until merged), keeps original evidence authority and scopes IDs by repository. It does not expand ordinary AAET ingestion or establish live model, service or user outcomes.

## Unified AAET test discovery

Use the [test registry](../catalogue/test_registry.json) as an exact-ID routing index and the [integration contract](../integration/README.md) for agent, RAG and proposed MCP usage. Resolve each record to its canonical source ID in this package; the registry and proposal reconciliation are derived navigation assets, not additional evidence. Only the explicit allowlist is eligible. The federated lock remains an immutable historical benchmark; refreshing this AAET package does not silently change it.

The [selection and definition contracts](../integration/TEST_DEFINITIONS_AND_SELECTION.md) add editorial routing metadata and a metadata-only definition manifest with native source locators. They are not additional retrieval evidence. Do not expose this review corpus or evaluator answer keys to a model undergoing independent assessment. The existing allowlist and published source pin remain unchanged.

## Operational evidence boundary

The [test-management guide](../integration/TEST_MANAGEMENT.md) provides separate local review and record contracts. Operational calibration outputs, private product assessment records, finding/defect records, research evidence and release decisions are not knowledge-base sources. Do not add integration instructions, schemas, draft templates or result projections to the existing allowlist. Retain the canonical guidance sources and their evidence limitations; never substitute an operational or synthetic result for evidence about actual users or conformance.

## Task-based cross-repository navigation

The [cross-repository test-management guide](../integration/CROSS_REPOSITORY_RETRIEVAL.md) adds editorial task routes, scoped exact-ID lookup, citation locators and a selectable experimental ranking method across the same frozen public corpus. The route metadata, tool contracts and evaluation outputs are not source evidence. The verified metadata projection retains original repository, source revision, blob, span, declared status, approval and authority without repeating passage text or answer values. The local AAET source allowlist, generated chunks and source pin are unchanged; the historical federated pin is not silently refreshed. See the [measured trial](federated/Complementary_Results.md) for both improvements and remaining evidence gaps.

## Final integration boundary

The [final readiness guide](../integration/FINAL_READINESS.md) specifies the local review-only operation contracts and checked package fingerprint. A future host must enforce independent access control, isolate the assessment model from the review corpus and evaluator, validate citation identity and independently review evidence sufficiency. The reference returns metadata-only locators and no answer decision. The operation manifest, integration schemas and readiness fingerprint are not additional RAG source evidence. The historical locks, current local source selection and generated chunks are unchanged.

## Multi-stage retrieval and evidence assurance

The [Batch 5 experiment](federated/Multistage_Results.md) tests bounded question decomposition, complementary retrieval and an optional local latent hybrid; fielded remains the default. The [review workflow](../integration/EVIDENCE_ASSURANCE.md) provides local scoped candidate planning and exact extractive claim controls with independently approved evidence requirements. The metadata results are not proof of semantic support or actual answerability; keep all private inputs outside the corpus. The existing source selection, locks, chunks and original benchmarks remain unchanged.

## Current pilot 0.3 test management

The [current integration guide](../integration/PILOT_03.md) describes seven implemented synthetic 0.3 controls and 44 remaining proposals, with metadata-only definition locators and provisional functional requirements associations for all records. This does not repin the source snapshot: AAET-S007 remains the historical design proposal, while AAET-LOCAL-P03 identifies the new local evaluator-only definition file. Resolve executable status in the current catalogue, not in historical RAG material. New runner/fixture sources, mappings, dispositions and result metadata are not eligible as general knowledge or evaluator answers for an assessed model.
