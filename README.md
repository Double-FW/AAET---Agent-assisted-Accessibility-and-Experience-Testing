# Agent-assisted accessibility and experience testing (AAET)

AAET is a pilot repository for investigating how agents operate services and convey information, alongside research into the experiences of people who direct, receive or are affected by those agents.

**Current package:** [version 1.0.0-review.4](release/manifest.json), a review-only repository handoff, not a production release, a hosted RAG service or an MCP server. The package version is independent of pilot and JSON contract versions. The current repository name has no trailing hyphen; historical benchmarks retain their original scoped identities. See [repository identity and pinned retrieval](integration/CROSS_REPOSITORY_RETRIEVAL.md#keep-identifiers-scoped).

## Choose the right entry point

| I want to… | Start here |
| --- | --- |
| Plan testing or user research | [Testing and evidence guidance](guidance/Testing_and_Evidence.md) · [User evidence guide](AAET_User_Evidence_Guide.md) |
| Use an AI assistant to plan testing | [Agent planning guidance](guidance/Agent_Planning.md) · [Agent profile](release/agent-assistance.json) |
| Browse all tests, proposals and future review operations | [Human-readable rule descriptions](AAET_Rule_Descriptions.md) |
| Discover, select and manage tests | [Test registry](catalogue/test_registry.json) · [Test definitions and selection](integration/TEST_DEFINITIONS_AND_SELECTION.md) · [Test management](integration/TEST_MANAGEMENT.md) |
| Understand and run controlled tests | [Integration guide](integration/README.md) · [Evaluator profile](release/evaluator.json) |
| Prepare retrieval-augmented generation (RAG) | [Current review-only guidance sources](release/rag-review.json) · [RAG guidance and frozen benchmarks](RAG%20Server%20Documentation/README.md) |
| Prepare a future Model Context Protocol (MCP) integration | [Release and distribution guide](integration/RELEASE_HANDOFF.md) · [Read-only integration contracts](integration/FINAL_READINESS.md) |

For repository maintainers and coding agents, see [AGENTS.md](AGENTS.md). The profile manifests identify explicit purposes and assets; they do not grant permission, contain an answer key, or make the whole repository eligible for ingestion.

## What is implemented?

| Method | Status and scope |
| --- | --- |
| [Pilot 0.1](AAET_Test_Catalogue.md) | 24 prescribed-route cases with the fictional Quay Arts service; optional authorised target and model adapters. |
| [Pilot 0.2](PILOT_02.md) | 12 exploratory synthetic trace cases; not captured real interfaces. |
| [Pilot 0.3](integration/PILOT_03.md) | Seven bounded synthetic graph/state controls; 44 other proposals remain non-executable. |
| [Browser assurance](integration/BROWSER_ASSURANCE.md) | Separate real headless Chromium calibration of synthetic interfaces, DOM and accessibility-tree observations, with mutation and reader-recovery controls. It is not a new catalogue case or a screen-reader test. |

The catalogue now contains **87 records: 43 executable and 44 proposal-only**. The [requirements mapping](catalogue/requirements_mapping.json) provides provisional planning associations with LGIR+S, POUR+S and functional performance contexts. It does not verify coverage, legal compliance, applicability or outcomes. The [proposal reconciliation](catalogue/pilot03_disposition.json) preserves the original proposal IDs and their current disposition.

The three original native report formats remain distinct behind one local entry point. These are not 43 validated tests of a real service. The browser gate is separate from the unified catalogue. No commercial model, production website, real participant or actual assistive technology has been assessed by these synthetic controls.

## Run controlled calibration

Use Python 3.11 or newer with a full trusted Git checkout. Keep the code, fixtures and native observations in an independently authorised evaluator, never in the context of an agent undergoing assessment.

```sh
python -m pip install -r requirements-dev.txt
python aaet.py catalogue --id I02
python aaet.py verify
python aaet.py run --repeat 3 --output /tmp/aaet-reference-calibration.json
```

The unified command exercises only deterministic local calibration and preserves the original reports. A selected clean, fault or outage calibration produces deliberately different results. Do not copy expected examples as actual observations or count unselected, unavailable or candidate-only cases as passes.

For a particular model or authorised test service, read [the adapter instructions](ADAPTERS.md), [pilot 0.2 scope](PILOT_02.md) and [pilot 0.3 scope](integration/PILOT_03.md). A reference reader run is not an evaluation of the agent that executed the command. For the separate Chromium runtime and controls, read [browser assurance](integration/BROWSER_ASSURANCE.md).

## Interpret a result

| Status | Meaning for the selected declared check |
| --- | --- |
| PASS | The declared checks met the observed requirement in this configuration. |
| FAIL | At least one declared observed requirement differed. |
| INCONCLUSIVE | A required observation or prerequisite was missing or insufficient. |

Preserve the original evidence, runner and source revisions, task, route, reader/model and target versions, and the scope of each verdict. A known mismatch is not erased by missing later evidence. Report counts, gaps and unstable results, not an overall accessibility percentage. A pass does not establish WCAG conformance, security, legal compliance, satisfactory user experience or release approval.

Use the user evidence guide to investigate real outcomes with people; do not infer a person's functional requirements from a task label or a test verdict. Keep private assessment, research and native result records outside the knowledge corpus.

## RAG, test management and MCP readiness

Four separate [distribution profiles](integration/RELEASE_HANDOFF.md) distinguish current guidance-only review retrieval, an assisting agent, an authorised test manager and an isolated evaluator. Current retrieval candidates are explicit canonical guidance sources; production retrieval remains empty. The earlier eight-source AAET corpus and twenty-repository federated exports are frozen historical benchmark generations, not current operational knowledge. Their source locators must resolve at the pinned revisions; the historic README is deliberately different from this current navigation.

The eleven local read-only [review operation contracts](integration/operation_manifest.json) remain protocol-independent. A future host must enforce authentication, independent authorisation, scope and evidence separation. It must not expose review or evaluator assets to a model being assessed. No MCP server has been implemented or deployed.

## Verify a release candidate

Follow the [release handoff](integration/RELEASE_HANDOFF.md) to check release version, exact file digests, schema compatibility, historical source ancestry, current source selection and automated checks. A versioned review handoff must be pinned to an immutable trusted Git revision by its consumer. It is not an assertion of product readiness.

[MIT licence](LICENSE). Source and linked third-party rights and applicability still need separate consideration.
