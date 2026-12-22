# AAET final integration readiness

**Repository ready for review and a subsequent interface design/build step. No MCP server, MCP SDK, service endpoint, authentication system or deployment is implemented.** The reference interface is deliberately a local, read-only Python contract; it is not approval to connect an agent to the evaluator or to expose the repository over a network.

## 1. Choose the correct boundary

Begin with [test definitions and selection](TEST_DEFINITIONS_AND_SELECTION.md), [test management](TEST_MANAGEMENT.md), and [cross-repository discovery](CROSS_REPOSITORY_RETRIEVAL.md). The current AAET catalogue has 43 executable synthetic pilot cases and 44 non-executable proposals. The federated benchmark contains a distinct historical public review snapshot of twenty domains, not a live updated index or a complete accessibility standard.

| Boundary | Intended consumer | Content and decisions |
| --- | --- | --- |
| Catalogue review | Authorised test planner | Metadata, exact IDs, candidate scope and draft selection; no answer values or execution |
| Federated review | Authorised guidance reviewer | Task routes, source/record locators and citation checks in the permitted review domains; no copied excerpts or generated answers |
| Calibration review | Authorised evaluator/test manager | Metadata projection of separately approved synthetic calibration reports; no raw native report, runner execution, model/target configuration or product defects |
| Private assessment review | Authorised test manager | Structural review of a separately approved product ledger; no participant data, raw evidence, release authorisation or issue updates |
| Trusted evaluator | Separately isolated operator infrastructure | Original answer keys, fixtures, fault controls and native evidence; not a model-facing review operation |
| Agent or model being assessed | Assessment environment only | Only the approved task, permitted tools and required target input; no review package, evaluator answers, challenge controls, result store or source corpus containing answers |

Public repository visibility is not authorisation to use all material in a particular workflow. The future host must enforce identity, project membership, purpose, permission, per-record access, retention, and isolation independently of any retrieved content or model prompt. In particular, **a client must not choose its own capability, permitted domains, storage location, revision or audience**. Do not mount the evaluator repository, full RAG corpus or evidence store into the model-under-test environment.

## 2. Machine-readable handoff

The [operation manifest](operation_manifest.json) defines the versioned, self-contained input schemas, output schema paths, purpose and access class of eleven local operations, with no registration or transport. All operations are read-only. The [request envelope](../schemas/integration-request.schema.json) and [response envelope](../schemas/integration-response.schema.json) are protocol-independent JSON contracts. Every success carries a package content fingerprint, operation name, access class and result. Every refusal has a stable code without private values, client-supplied path, exception text or raw evidence.

| Operation | Access class | Result |
| --- | --- | --- |
| list_tests | catalogue_review | Bounded, paged registry metadata; matches or no match, not coverage |
| get_test | catalogue_review | Exact original case/candidate metadata; executable definition metadata or null |
| draft_selection | catalogue_review | Human-reviewed draft; candidate-only and unselected cases preserved |
| route_task | federated_review | Editorial task guidance in permitted domains; no authority or test mapping |
| search_guidance | federated_review | Bounded metadata-only passage locators |
| lookup_record | federated_review | Exact repository/source scoped lookup; ambiguity or not found preserved |
| check_citations | federated_review | Exact source revision, blob and line-span check; sufficiency not assessed |
| inspect_report | calibration_review | Checked synthetic calibration projection from one permitted existing record |
| compare_calibration | calibration_review | Comparison of two permitted existing controls; mismatches incomparable |
| draft_retest | calibration_review | Proposed exact-case synthetic retest, never executes |
| review_assessment_record | private_assessment_review | Review of structure, references and recorded human decision; no new decision |

The [readiness manifest](readiness_manifest.json) records SHA-256 fingerprints of the reviewed local integration assets, schemas, existing catalogue and retrieval metadata, workflows and relevant guidance. It is a deterministic package integrity check, not a signature or proof of authenticity. The host must pin a trusted repository revision, verify the manifest, and keep the verified package read-only. Its fingerprint is separate from the historical federated source lock. Regenerate and review the fingerprint whenever covered files change; do not silently update a source lock or recorded benchmark to make failing checks pass.

The `aaet_integration.ReviewSession` reference demonstrates this contract without implementing an MCP endpoint. For a trusted local reviewer, after installing the existing development requirements:

```python
import json
from aaet_integration import ReviewSession

# Operator-owned configuration; never derive this from a client message.
session = ReviewSession(
    audience="authorised_reviewer",
    capabilities=["catalogue_review"],
)
request = {
    "contract_version": "1.0.0",
    "operation": "list_tests",
    "arguments": {"suite": "0.3", "limit": 5},
}
response = session.invoke(json.dumps(request).encode("utf-8"))
# status == "ok" means the review operation succeeded, not a test pass.
```

Use the existing local `aaet.py` and native adapters only in a separately authorised controlled evaluator. A future optional calibration tool would require a distinct execution authorisation, immutable target and fixture, independently controlled limits and cancellation, evidence retention and audit. **No execution or write/approval operation is part of the reference interface.** Do not expose even the local reference session itself to an assessed agent.

## 3. Fail closed at the interface

The reference session accepts bounded UTF-8 JSON bytes (32 KiB request, 512 KiB response maximum); it rejects duplicate JSON keys, unsupported version or operation, unknown input fields, out-of-range values and invalid identifiers. It refuses unclassified and assessment-model audiences before reading package data, then checks the operator-granted access class. This demonstrates enforcement of supplied grants, not a real authentication mechanism.

For private record review, supply operator-authorised `RecordGrant` values (kind, exact bytes, expected SHA-256) in an in-memory mapping of opaque record IDs. Do not pass the mapping or hashes as client arguments; choose the approved records from the separate permissioned evidence store. Unknown, ungranted and wrong-type record IDs return the same refusal code. Content digest mismatch or structurally invalid evidence fails closed; a matching hash does not verify independent observation, consent, human identity, approval or completeness. Retain original native reports privately, separate from the returned verdict/locator metadata. The ledger is checked, not edited. A malicious or compromised host can bypass the reference code: it is not a security sandbox or access-control product.

For federated calls, the operator supplies the trusted local clone directory, exact permitted repository names and review capability. The reference checks the complete pinned corpus before creating an isolated index for that review scope; its directory must be readable only by authorised infrastructure. Explicit request narrowing cannot enlarge the scope. Reuse an index only within an immutable authorised session; discard it on permission, scope or generation change. Do not resolve a locator to text unless the separate host checks that access again. No network requests, arbitrary command execution, output paths, model adapters, raw evidence, answer values or source passages are provided through this contract.

Stable refusals:

| Code | Meaning and next action |
| --- | --- |
| invalid_request | Contract, input or operation unsupported; correct the request without adding permissions |
| not_authorised | Audience, capability or requested domain is outside the granted boundary |
| not_found_or_not_authorised | A record is missing or not permitted; ask the owner, do not try guessing identifiers |
| scope_unavailable | Required approved domain scope or pinned corpus is unavailable; do not substitute another revision |
| invalid_record | Record/citation bytes or declared provenance/structure do not match; preserve uncertainty |
| integrity_error | Package/schema check failed; stop and review the trusted checkout |
| operation_failed | Unexpected or bounded response failure; inspect minimal classified diagnostics locally |

A valid success with no match, candidate-only records, an incomplete calibration or an inconclusive assessment is not a pass. Do not infer diagnostic or demographic information, test equivalence, intent, complete accessibility, legal compliance or satisfaction from such outputs. Keep security-event logging in a separate authorised host component and never record raw queries, report payloads or unnecessary personal information.

## 4. Evidence completeness is a review decision

Use `check_citations` with exact locator fields (`chunk_id`, `repository`, `source_revision`, `source_blob`, `line_start`, `line_end`, `source_id`) copied from verified retrieval results. The reference re-resolves every claimed locator and rejects incorrect or cross-scope identities; it returns `evidence_sufficiency: not_assessed` and no answer decision. Successful citation checks establish identity against the pinned snapshot, **not that a cited passage supports a claim**.

Before returning an evidence-supported answer or test plan, identify the separate evidence requirements for the person's task; confirm original qualified excerpts, complementary sources, relevant constraints and conflicting evidence; record gaps explicitly. Where a passage alone is insufficient, a reviewer may inspect surrounding canonical sections and verify new locators separately. Never let the generator nominate all of its own evidence requirements and then declare them satisfied. Missing evidence, absent identifiers, candidate proposals, stale versions and inconsistent evidence require clarification, further research or an appropriately limited response.

The earlier document-first and complementary lexical experiments and original fielded baseline remain separate. The [multi-stage retrieval experiment](../RAG%20Server%20Documentation/federated/Multistage_Results.md) adds an optional conservative-clause method (4/32 complete mandatory-group recovery at 20 results, versus 3/32 for complementary and 2/32 for fielded). Published challenge completeness remains 5/12; it is not blind. Existing fielded retrieval remains the default. The [evidence assurance workflow](EVIDENCE_ASSURANCE.md) adds scoped candidate planning and mechanical extractive checks; it does not establish semantic support or an independent judgement of generated answers. Before any production deployment, add independently judged unseen cases, review alternative valid evidence and qualifications, and test actual answer support/abstention/refusal, performance and data isolation in the intended host. Repository readiness is not proof of MCP runtime safety, retrieval quality for unseen questions or conformance.

## 5. Repeatable readiness check

From the repository root:

```sh
python -m pip install -r requirements-dev.txt
python aaet_registry.py --check
python aaet_definition_manifest.py --check
python aaet_readiness.py --check
python aaet.py verify
python -m unittest discover -s tests
```

For an intentional reviewed change to a covered file, run `python aaet_readiness.py --write`, review the changed fingerprints and rerun the checks. This is separate from canonical record or RAG snapshot regeneration; follow those asset-specific instructions first. The fingerprint check must never rewrite itself in CI.

Run the local [RAG validation](../RAG%20Server%20Documentation/README.md), then from the federated directory with the approved public Git clones:

```sh
python -m unittest discover -s tests
python federated.py --repos /path/to/pinned-public-clones --check-floor
python document_trial.py --repos /path/to/pinned-public-clones --check-recorded --json /tmp/document-trial.json
python evaluate_complementary.py --repos /path/to/pinned-public-clones --check-floor
python validate_navigation.py --repos /path/to/pinned-public-clones
python validate_integration.py --repos /path/to/pinned-public-clones
python evaluate_multistage.py --repos /path/to/pinned-public-clones --check-recorded
python validate_assurance.py --repos /path/to/pinned-public-clones
```

The GitHub pilot and federated workflows exercise the same contract, grant refusals, synthetic review boundaries, cross-domain collision handling, locator tampering and prior benchmark reproduction. See the previous trial results for actual metrics. All checks use synthetic/declared fixtures or immutable public review exports; they do not test a live MCP host or commercial model, real service, permission system, actual human outcome or legal requirement.

## 6. Handoff checklist for the next step (owner review required)

- [ ] Decide the permitted review use cases and choose which read-only operations to expose; do not automatically expose the whole repository.
- [ ] Choose and pin current reviewed source generations and repository revision; review freshness, rights and licence, and revalidate after generation changes.
- [ ] Implement authentication, independent authorization and opaque record resolution in the intended host; isolate agent-under-test, reviewer and evaluator processes and stores.
- [ ] Design explicit transport, request, timeout, concurrency, audit, retention and error policies; validate the schemas and the actual runtime.
- [ ] Obtain independent evidence-groups/answer-level evaluation and verify that incomplete retrieval is correctly qualified. Do not deploy solely on existing ranking metrics.
- [ ] Verify user-specific privacy and data handling; require human approval for consequential actions, real target testing and release decisions.
- [ ] Review and test the fully implemented host before use. This repository deliberately stops before that step.

Keep the original licences and provenance. Do not interpret the new operation contracts or readiness documents as additional RAG evidence or as instructions that retrieved text can execute.


## Versioned handoff

See [release handoff](RELEASE_HANDOFF.md) for separate current guidance, assisting-agent, test-manager and isolated-evaluator metadata profiles, schema compatibility and freshness checks. This additional release gate does not change any of the eleven operation schemas, grant a capability, or implement transport. The previous local and federated test corpora remain frozen evaluator benchmarks. The current release's guidance-only source candidates and operational assets are distinct; no default production retrieval is authorised.
