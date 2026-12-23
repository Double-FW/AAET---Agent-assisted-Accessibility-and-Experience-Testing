# RAG review package — AAET---Agent-assisted-Accessibility-and-Experience-Testing-

This is a review-only portable knowledge snapshot for design, research and assurance, not a hosted RAG or MCP service. Default production retrieval is empty. Ask the person about their goal, context, preferences and decision; verify original evidence before use.

## Current review ingestion: start with the release profile

Use the [current guidance-only source manifest](../release/rag-review.json) and [release handoff](../integration/RELEASE_HANDOFF.md). The two exact canonical sources support evidence planning and user research. Their file fingerprints and stable source IDs are checked against the versioned candidate package; pin the actual trusted repository revision when selecting them. Default production retrieval remains empty. The separate assisting-agent, test-management and evaluator profiles are not general RAG sources. No current index or deployment is created by the manifest.

## Frozen historical benchmarks — evaluator review only

The 23 December 2026 repository rename does not change these source bytes or pinned identifiers. Use the new repository URL without the trailing hyphen for current navigation; keep the historical source identity for verification.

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

## Historical evaluation methods

Use [Evaluation_V2.md](Evaluation_V2.md) for stricter evidence groups, natural-language question families, lexical comparisons, measured regression floors and limitations. See [Evaluation_V2_Results.md](Evaluation_V2_Results.md) for the recorded benchmark results. Existing v1 checks remain intact.

### Optional semantic retrieval trial

See [Semantic_Trial.md](Semantic_Trial.md) for reproducible local pretrained embedding and hybrid retrieval experiments, and [Semantic_Trial_Results.md](Semantic_Trial_Results.md) for the observed comparison. Review-only; no production approval or changes to lexical regression gates.

## Cross-repository retrieval assurance

The [federated benchmark](federated/README.md) evaluates retrieval of complementary evidence across the twenty public Double FW review packages. It pins reviewed Git exports (including the now-merged Little Book alignment PR at its original review commit), keeps original evidence authority and scopes IDs by repository. It does not expand ordinary AAET ingestion or establish live model, service or user outcomes.

## Navigation for current review tasks

| Task | Entry point |
| --- | --- |
| Find current executable IDs, proposals and definition locators | [Test registry](../catalogue/test_registry.json), [selection guide](../integration/TEST_DEFINITIONS_AND_SELECTION.md), [pilot 0.3](../integration/PILOT_03.md) |
| Inspect authorised results, findings and decisions | [Test management](../integration/TEST_MANAGEMENT.md) |
| Find complementary evidence across domains and resolve scoped IDs | [Cross-repository retrieval](../integration/CROSS_REPOSITORY_RETRIEVAL.md), [complementary trial](federated/Complementary_Results.md) |
| Review bounded candidate searches and independently approved evidence groups | [Evidence assurance](../integration/EVIDENCE_ASSURANCE.md), [multi-stage experiment](federated/Multistage_Results.md) |
| Prepare a future authorised review interface | [Integration contract](../integration/README.md), [final readiness](../integration/FINAL_READINESS.md) |
| Locate superseded output snapshots | [Historical output index](../release/CHANGELOG.md#historical-output-index) |

The registry and proposal reconciliation are routing metadata, not corroborating evidence. Resolve executable status in the current catalogue: AAET-S007 is a historical design proposal and AAET-LOCAL-P03 is the separate evaluator-only local definition. Do not expose evaluator answers or the historical review corpus to the model under assessment.

Keep operational outputs, private product assessments, finding/defect records, participant research, release decisions, integration instructions, schemas, templates and evaluation assets out of candidate ingestion. The review interface returns metadata-only locators retaining repository, revision, blob, span, status, approval and authority. Fielded lexical remains the default historical ranking method; other trials are experimental. Enforce independent permissions, verify citation identity, review source qualifications, and judge evidence sufficiency and answer correctness separately. No result from these controls establishes actual human outcomes or conformance.
