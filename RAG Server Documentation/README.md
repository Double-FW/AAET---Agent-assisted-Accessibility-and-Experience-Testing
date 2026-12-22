# RAG review package — AAET---Agent-assisted-Accessibility-and-Experience-Testing-

This is a review-only portable knowledge snapshot for design, research and assurance, not a hosted RAG or MCP service. Default production retrieval is empty. Ask the person about their goal, context, preferences and decision; verify original evidence before use.

## Current review ingestion: start with the release profile

Use the [current guidance-only source manifest](../release/rag-review.json) and [release handoff](../integration/RELEASE_HANDOFF.md). The two exact canonical sources support evidence planning and user research. Their file fingerprints and stable source IDs are checked against the versioned candidate package; pin the actual trusted repository revision when selecting them. Default production retrieval remains empty. The separate assisting-agent, test-management and evaluator profiles are not general RAG sources. No current index or deployment is created by the manifest.

## Frozen historical benchmarks — evaluator review only

The earlier eight-source [selection](source_selection.json), [inventory](Source_Inventory.json), [chunks](chunks.jsonl), [chunk manifest](chunk_manifest.json) and historical routes are retained byte-for-byte for reproducing the existing evaluations. They contain synthetic test definitions and historical status, and are not a current distribution or ingestion allowlist. Do not give them to an agent under assessment. The source labelled AAET-S008 is the earlier README at the pinned Git revision, not the current root README. Existing historical source paths, case IDs, chunks, benchmark queries and floors remain unchanged. Do not silently regenerate the historical corpus to match the current root.

Read the [ingestion contract](RAG_Ingestion_Specification.md), [metadata](Source_Metadata_Specification.md), [answer governance](RAG_Answer_Governance.md), [deployment](RAG_Deployment_Guide.md), [evaluation](RAG_Evaluation_Framework.md) and [task prompts](Task_Prompts.md) as historical review guidance; the current release handoff takes precedence for source selection and asset boundaries. Prompts are examples, not permission.

## Verify current source freshness and reproduce the old benchmark

From the repository root in a full Git clone (Python 3.11+):

    python -m pip install -r requirements-dev.txt
    python aaet_readiness.py --check
    python aaet_release.py --check

From this package directory:

    python -m pip install -r requirements.txt
    python build_reference.py --check
    python chunk_sources.py --check
    python eval_retrieval.py --validate --run --minimum-chunk-hit-five 23
    python eval_retrieval.py --questions eval_holdback.json --validate --run
    python eval_v2.py --check-floor
    python -m unittest discover -s tests

The older `build_reference.py --freshness` checks whether historical selection matches HEAD and returns 2 for the deliberately updated README. The release gate independently validates recorded ancestry and exact expected drift, and rejects unexpected historical changes. Do not treat this deliberate drift as current guidance staleness. The scheduled read-only monitor checks current package/source digests, historical integrity and public upstream default HEADs; differences require review, and no benchmark refresh, ingestion, branch, PR or deployment is performed automatically. A new benchmark generation must be reviewed separately. See [baseline results](Baseline_Results.md) for historical measurements, not end-to-end assurance.

[Repository licence](../LICENSE). The repository licence is separate from source and linked third-party rights.

## Evaluation v2

Use [Evaluation_V2.md](Evaluation_V2.md) for stricter evidence groups, natural-language question families, lexical comparisons, measured regression floors and limitations. See [Evaluation_V2_Results.md](Evaluation_V2_Results.md) for the current results. Existing v1 checks remain intact.

## Optional semantic retrieval trial

See [Semantic_Trial.md](Semantic_Trial.md) for reproducible local pretrained embedding and hybrid retrieval experiments, and [Semantic_Trial_Results.md](Semantic_Trial_Results.md) for the observed comparison. Review-only; no production approval or changes to lexical regression gates.

## Cross-repository retrieval assurance

The [federated benchmark](federated/README.md) evaluates retrieval of complementary evidence across the twenty public Double FW review packages. It pins reviewed Git exports (including the Little Book alignment PR until merged), keeps original evidence authority and scopes IDs by repository. It does not expand ordinary AAET ingestion or establish live model, service or user outcomes.

## Unified AAET test discovery

Use the [test registry](../catalogue/test_registry.json) as an exact-ID routing index and the [integration contract](../integration/README.md) for agent, RAG and proposed MCP usage. Resolve each record to its canonical source locator at the appropriate version; the registry and proposal reconciliation are derived navigation assets, not additional evidence. Only the current guidance-only manifest is a candidate for review ingestion. The federated lock remains an immutable historical benchmark; refreshing this AAET package does not silently change it.

The [selection and definition contracts](../integration/TEST_DEFINITIONS_AND_SELECTION.md) add editorial routing metadata and a metadata-only definition manifest with native source locators. They are not additional retrieval evidence. Do not expose this review corpus or evaluator answer keys to a model undergoing independent assessment. The historical allowlist and published source pin remain unchanged.

## Operational evidence boundary

The [test-management guide](../integration/TEST_MANAGEMENT.md) provides separate local review and record contracts. Operational calibration outputs, private product assessment records, finding/defect records, research evidence and release decisions are not knowledge-base sources. Do not add integration instructions, schemas, draft templates or result projections to the existing allowlist. Retain the canonical guidance sources and their evidence limitations; never substitute an operational or synthetic result for evidence about actual users or conformance.

## Task-based cross-repository navigation

The [cross-repository test-management guide](../integration/CROSS_REPOSITORY_RETRIEVAL.md) adds editorial task routes, scoped exact-ID lookup, citation locators and a selectable experimental ranking method across the same frozen public corpus. The route metadata, tool contracts and evaluation outputs are not source evidence. The verified metadata projection retains original repository, source revision, blob, span, declared status, approval and authority without repeating passage text or answer values. The historical local AAET source allowlist, generated chunks and source pin are unchanged; the historical federated pin is not silently refreshed. See the [measured trial](federated/Complementary_Results.md) for both improvements and remaining evidence gaps.

## Final integration boundary

The [final readiness guide](../integration/FINAL_READINESS.md) specifies the local review-only operation contracts and checked package fingerprint. A future host must enforce independent access control, isolate the assessment model from the review corpus and evaluator, validate citation identity and independently review evidence sufficiency. The reference returns metadata-only locators and no answer decision. The operation manifest, integration schemas and readiness fingerprint are not additional RAG source evidence. The historical locks, historical local source selection and generated chunks are unchanged. Current review source candidates are separate.

## Multi-stage retrieval and evidence assurance

The [Batch 5 experiment](federated/Multistage_Results.md) tests bounded question decomposition, complementary retrieval and an optional local latent hybrid; fielded remains the default. The [review workflow](../integration/EVIDENCE_ASSURANCE.md) provides local scoped candidate planning and exact extractive claim controls with independently approved evidence requirements. The metadata results are not proof of semantic support or actual answerability; keep all private inputs outside the corpus. The historical source selection, locks, chunks and original benchmarks remain unchanged.

## Current pilot 0.3 test management

The [current integration guide](../integration/PILOT_03.md) describes seven implemented synthetic 0.3 controls and 44 remaining proposals, with metadata-only definition locators and provisional functional requirements associations for all records. This does not repin the source snapshot: AAET-S007 remains the historical design proposal, while AAET-LOCAL-P03 identifies the new local evaluator-only definition file. Resolve executable status in the current catalogue, not in historical RAG material. New runner/fixture sources, mappings, dispositions and result metadata are not eligible as general knowledge or evaluator answers for an assessed model.
