# Test definitions, selection and bounded calibration

**Status:** pilot preparation, review-only. These are protocol-independent files and Python functions, not an MCP server or production approval.

## Sources of truth

Keep original IDs and the method-specific native definitions in [contract.json](../contract.json) (0.1) and [pilot02_cases.py](../pilot02_cases.py) (0.2). The [0.3 proposal](../proposals/pilot-0.3-test-design.md) remains the original design reference. Seven bounded native [0.3 controls](PILOT_03.md) are executable and 44 remain candidates. The original test evaluators retain their semantics, including independent expected-state checks and their limitations.

| Asset | Intended consumer | Authority |
| --- | --- | --- |
| [Test registry](../catalogue/test_registry.json) | Test management, exact ID lookup and routing | Derived navigation; 87 records, 43 executable and 44 proposed |
| [Selection profiles](../catalogue/selection_profiles.json) | Maintainers | Editorial task, risk and stated-requirement vocabulary; not verified coverage |
| [Proposal relationships](../catalogue/proposal_relationships.json) | Test designers | Editorial links to existing cases, not duplicate evidence |
| [Test definition manifest](../catalogue/test_definition_manifest.json) | Test management and trusted evaluator | 43 source locators, common observation requirements and source/record/dependency hashes; no consolidated answer values |
| [Schemas](../schemas/) | Implementers and CI | Shape and interface validation; schema validity does not establish a test result |

The definition manifest is deliberately metadata-only: expected values, fault injections and native scenario records are not copied into it. The trusted evaluator resolves the original local native records and checks their hashes. **Keep original answer keys and evaluator context away from the model under test.** A future service must isolate evaluator-only access from the agent being assessed, even though this repository is public. Do not use a model exposed to the answer key to claim independent model performance. Neither derived metadata asset is an additional RAG evidence source. Existing RAG sources include public test definitions, so do not connect that review corpus to a test subject during independent calibration. A real model should receive only the permitted task inputs and service observations; it must not receive expected outcomes, fault configurations or evaluator decisions before execution.

Regenerate both derived metadata assets after canonical changes:
```sh
python aaet_registry.py
python aaet_definition_manifest.py
python aaet_registry.py --check
python aaet_definition_manifest.py --check
```

## Discovery, selection and backlog

Use [the registry vocabulary](../catalogue/selection_profiles.json) to select task, risk and stated requirements. A query is a literal title/goal word filter (not a semantic retrieval or applicability engine). All supplied filters are ANDed; repeating a filter requires all selected tags. Exact IDs are case-insensitive in the CLI and canonical uppercase in exported records. Numbered principle criteria come from existing pilot records, are not confirmed normative mappings, and are absent for 0.3. Access-need tags refer to scenario context, not people or coverage of a functional performance group. For example, captions and step-free route are explicit requirements; a simulated accessibility-tree input is not evidence of visual accessibility. General preference tags are only routing clues.

```sh
python aaet.py catalogue --task verify --risk unobserved_outcome
python aaet.py plan --need step_free_route
python aaet.py plan --status proposal_only
python aaet.py plan --need photosensitivity
```

The draft plan separates executable matches from candidate-only matches, retains original sources and limitations, identifies unselected executable cases, and records the registry digest. No selection is a release decision. Zero matches, including an unrepresented need, mean the catalogue has not provided a match; they do not mean the requirement is inapplicable, satisfied or impossible to test. Review actual service tasks, stated needs, permissions and available observers before defining a test plan. Do not infer someone's functional needs from a label. Consult [user evidence guidance](../AAET_User_Evidence_Guide.md) for research and broader test evaluation.

For original 0.3 rules, the top 15 priorities are taken directly from the proposal's ranked table, not inferred or reranked. Remaining candidates have null priority. The draft plan orders candidate records by rank, then by ID. Related existing test IDs are suggestions for developing variants or extensions, never automatic substitutions. The five mixed-evidence candidates require machine observations and contextual research, not simulated participant reports.

## Execute only an explicitly reviewed selection

```sh
python aaet.py definition --id I02
python aaet.py run --id I02 --id M01 --mode clean --repeat 3 --output selected-clean.json
python aaet.py run --id I02 --id M01 --mode fault --output selected-fault.json
python aaet.py run --id I02 --id M01 --mode outage --output selected-outage.json
```

`definition` returns only the definition manifest record, not the native answer key; it does not run the case. Discovery or planning never starts tests. The unified runner accepts only executable IDs and the 0.1/0.2/0.3 method, mode and bounded repeat count. Omit IDs to execute the selected full suite(s). Invalid, repeated, unknown, non-executable or out-of-suite IDs are rejected before any fixture starts; no silent filtering. The order is canonical, not the caller's order. Existing output files are not overwritten.

The combined report (version 1.2.0) includes the selected IDs, per-suite selected and unselected IDs, not-evaluated records, full native report for each successful execution, and hashes of the registry, definition manifest, wrapper and native dependencies. A native runner that could not report valid results is unavailable: no fabricated cases and no pass. A reported suite can contain FAIL or INCONCLUSIVE case results. The exit code describes the selected calibration only: 1 for any confirmed failure, otherwise 2 for missing/inconclusive evidence, otherwise 0. Unselected and proposed cases are not counted as passes. A challenge run deliberately induces faults or outages; do not create a service defect from a successful calibration challenge.

Native commands also accept repeated `--case-id` arguments for exact IDs in their supplied contract or scenario list, preserving the original contract hash and, for 0.1, the selected-contract hash. Omission preserves the previous full-run format. Use an authorised controlled target and independent evidence for external integration only as described in [adapter guidance](../ADAPTERS.md). The common wrapper never accepts a URL, executable path, external adapter, task-supplied code or arbitrary command.

## Interface contract independent of transport

| Operation | Implementation | Input | Result | Side effects |
| --- | --- | --- | --- | --- |
| Discover | `aaet_selection.discover(registry, **filters)` | [Selection request](../schemas/selection-request.schema.json); validate values against registry vocabulary | Registry records, each with status, source and scope | None |
| Plan | `aaet_selection.plan(registry, **filters)` | Same request | [Draft plan](../schemas/selection-plan.schema.json) | None |
| Read definition metadata | `aaet_definition_manifest.checked_definitions()` plus exact lookup by ID | Exact executable ID | [Definition manifest](../schemas/test-definition-manifest.schema.json) record; no answer values | None |
| Calibrate | `aaet.run_local(suites, mode, repeat, case_ids=None)` | [Calibration request](../schemas/calibration-request.schema.json) plus explicit permission | [Combined report](../schemas/calibration-report.schema.json) | Local deterministic fixtures and temporary files only |

The CLI writes calibration reports to caller-selected local paths for an operator. A future remote interface must never expose arbitrary output paths; it should generate a server-controlled destination. The Python functions validate shape and selection invariants but do not authenticate or enforce user identity. Any future integration must validate requests independently, resolve and pin an authorised repository revision, enforce permissions and scope, apply resource limits, and isolate execution. No server or MCP SDK is present.

## Verify

```sh
python -m pip install -r requirements-dev.txt
python aaet_registry.py --check
python aaet_definition_manifest.py --check
python aaet.py verify
python -m unittest discover -s tests
```

The development-only JSON Schema validator is used by CI to verify the derived metadata and interface schemas. Runtime Python APIs require no MCP or schema-validation package. These checks verify the synthetic calibration and data/selection contracts, not an arbitrary service, user outcomes, legal compliance or WCAG conformance.
