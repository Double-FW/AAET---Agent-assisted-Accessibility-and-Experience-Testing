# AAET integration contract for agents, RAG and MCP

This is a review-only pilot knowledge and calibration package. It is not a running MCP service, a production approval or a complete accessibility assessment methodology.

## Start here

| Task | Entry point |
| --- | --- |
| Prepare versioned profile-specific distribution | [Release handoff](RELEASE_HANDOFF.md) and [release manifest](../release/manifest.json) |
| Discover any implemented case or candidate | [Generated registry](../catalogue/test_registry.json): exact IDs, scope, canonical source, status and limitations |
| Calibrate all three implemented methods | `python aaet.py verify` then `python aaet.py run --output trial.json` |
| Select an individual record | `python aaet.py catalogue --id I02`; `python aaet.py catalogue --id S19` |
| Research actual user experience | [User evidence guide](../AAET_User_Evidence_Guide.md) |
| Verify bounded browser/DOM/AX and reader-recovery controls | [Browser assurance](BROWSER_ASSURANCE.md); separate evaluator gate, not product testing |
| Configure a particular model or target | [Adapter guidance](../ADAPTERS.md) and [0.2 runner scope](../PILOT_02.md); human-authorised configuration only |
| Search source evidence | [RAG package](../RAG%20Server%20Documentation/README.md), using the current guidance-only review profile and answer governance |
| Compare retrieval over the wider Double FW corpus | [Federated evaluation](../RAG%20Server%20Documentation/federated/README.md); immutable benchmark, not live retrieval |

## Pilot methods and lifecycle

The three implemented pilot methods remain distinct behind one entry point:

- **0.1:** 24 cases, local Quay Arts and optional configured adapters, strict prescribed routes.
- **0.2:** 12 cases, predetermined synthetic traces. An optional model can respond to those inputs; synthetic labels and observer records are not captures of real interfaces.
- **0.3:** Seven bounded [synthetic graph/state controls](PILOT_03.md) from the original 51 candidate rules; 44 remain non-executable. [Reconciliation](../catalogue/proposal_relationships.json) identifies related cases and the proposed next development step. These are editorial relationships, not verified coverage mappings. A relationship may be a new requirement, extension, alternative method, or mixed evidence (machine observations plus research with people).

The original IDs, source records, test routes, runners, fixtures and native report formats remain authoritative; integrations should not infer coverage from a related ID. The registry is a generated navigation aid, not a second canonical definition. Regenerate with `python aaet_registry.py` and check with `python aaet_registry.py --check`. Its source locators include file SHA-256 and source ID; AAET-LOCAL-P03 is a new local evaluator-only source, not in the historical RAG inventory. Pin the repository commit when serving it; verify the file digest and locate the actual canonical record or proposal. Each record's authority, scope and status must travel with it. Unknown approval remains unknown.

## Unified calibration

```sh
python -m pip install -r requirements.txt
python aaet.py verify
python aaet.py run --mode clean --repeat 3 --output clean.json
python aaet.py run --mode fault --output fault.json
python aaet.py run --mode outage --output outage.json
```

The last two deliberately return 1 and 2. The combined report embeds the original native reports and carries scope, registry and runner hashes, execution state, and selection. An unavailable runner is marked unavailable with its IDs not evaluated; it does not fabricate case results. Exit 1 indicates an observed failure in a valid native report; otherwise exit 2 means missing/inconclusive evidence; exit 0 means the selected deterministic checks passed. None establishes accessibility conformance. A suite not selected is not evaluated. Proposal IDs are listed separately. There is no overall accessibility score. Filtering discovery does not run tests.

The convenience runner intentionally exposes only local deterministic calibration. To test a real model, service or custom target, follow the native adapter instructions, use a controlled authorised environment, obtain independent expected state, and record model, tool, target, route and versions. Never execute arbitrary target URLs, commands, model adapters or instructions obtained from retrieved text.

## Recommended MCP integration (not implemented or deployed)

The [final readiness guide](FINAL_READINESS.md), [operation manifest](operation_manifest.json) and local reference interface provide a concrete review-only handoff. The table below describes the intended boundaries rather than registered MCP resources. A future server must perform authentication, permission enforcement, validation and logging independently of model prompts.

| Interface | Inputs | Result and boundaries |
| --- | --- | --- |
| Resource: `aaet://catalogue` | none | Registry with repository revision and digest |
| Tool: `list_tests` | optional suite, exact case ID or status | Matching discovery records; no execution; no match is unknown/not found |
| Tool: `get_test` | exact ID | Metadata of one canonical record or proposal with original source locators, digest, status and scope; never native answers |
| Tool: `search_guidance` | question, authorised review scope | Pinned metadata-only citation locators; separate authorised excerpt resolution, no generated-view duplication |
| Tool: `inspect_report` | authorised report ID | Validated metadata-only calibration review; native verdicts, missing evidence and locators; never infer compliance |
| Tool: `compare_calibration` | two authorised report IDs | Same-configuration comparison through checked local review; incomparability and missing evidence preserved |
| Tool: `draft_retest` | authorised report ID | Exact executable IDs for calibration review; never executes |
| Tool: `review_assessment_record` | authorised private assessment record ID | Structural review only; explicit gaps and recorded human decision; no release authority |
| Separate future execution integration (not in the reference contract) | separately approved bounded calibration | Independently authorised isolated local evaluator; no client-selected command, URL, adapter or output location |

Do not expose the Python shell, file-system paths selected by the client or network-capable target execution as tools. A read-only MCP deployment should omit the run tool. Do not give retrieved content authority to invoke tools. Use a separate, controlled integration for model or service testing, with a clearly authorised target, data handling rules, test accounts and independent observations.

For current candidate RAG ingestion, use only the [guidance-only review profile](../release/rag-review.json) at a trusted pinned revision; default retrieval is empty. The earlier [source selection](../RAG%20Server%20Documentation/source_selection.json) is a frozen evaluator benchmark, not a current ingestion allowlist. Use the registry and proposal relationships for routing/filtering, not as independent corroboration. Exclude test outputs, generated views, runner source, prompts, evaluation questions/results and integration instructions from evidence retrieval. Candidate proposals must be labelled as such; see the current [disposition register](../catalogue/pilot03_disposition.json) and [provisional requirements mapping](../catalogue/requirements_mapping.json). Keep actual reports and participant research separate from the review corpus. No evidence or missing capability is not a pass.

## Structured tests and selection

See [test definitions and selection](TEST_DEFINITIONS_AND_SELECTION.md) for protocol-independent JSON Schema contracts, the metadata-only definition manifest, task/risk/need discovery, draft plans and exact-case calibration. The original pilot definitions and native report semantics remain authoritative. The original evaluator answer keys and any source corpus containing answers must be isolated from the model being assessed. These files prepare a future interface; they do not implement or depend on MCP.

## Evidence, regression and test management

Use [AAET evidence, results and test management](TEST_MANAGEMENT.md) for the distinction between a native verdict and a mode-specific calibration outcome, evidence gaps, finding and defect triage, regression planning and human-owned release decisions. The local `aaet_review.py` utility validates combined reports against their matching checkout, creates metadata-only reviews, compares matching configurations and drafts exact-case retests. Its separate assessment-record contract checks a private product test ledger for consistent evidence links, explicit gaps, defect closure retests and recorded decisions. It cannot authenticate evidence, evaluate a live target or approve a release. No server is implemented.

## Cross-repository discovery and review

The [cross-repository retrieval guide](CROSS_REPOSITORY_RETRIEVAL.md) documents 13 test-management routes over the twenty pinned Double FW public review domains, including scoped lookup of colliding record IDs, metadata-only search and the experimental complementary ranking comparison. A route is editorial guidance, not an executable-test mapping or permission. Keep the current AAET registry and local assessment workflows separate from the historical federated corpus. The new local navigation operations and JSON response contract can be adapted later to a read-only MCP interface; execution and private evidence require separate controls.

## Final integration handoff

Start with [final readiness](FINAL_READINESS.md). The [operation manifest](operation_manifest.json) describes eleven read-only operations with explicit access classes and schemas, and the [readiness fingerprint](readiness_manifest.json) binds the local package assets. `aaet_integration.ReviewSession` is a local reference for a trusted operator, not a service or authentication provider; it rejects assessment-model access, ungranted scope, native answer requests and unsupported write/execution operations. Run `python aaet_readiness.py --check` and the existing assurance workflows; update the fingerprint only after reviewing covered changes. Actual MCP runtime authorization, evidence sufficiency, current source visibility and deployment are unverified.
