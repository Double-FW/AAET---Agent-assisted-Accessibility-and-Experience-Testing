# AAET evidence, results and test management

Status: review-only integration guidance and local validation. This is not a complete accessibility assessment method, a release gate, a running MCP service or a claim of conformance.

## 1. Choose the correct evidence path

| Goal | Use | What this establishes |
| --- | --- | --- |
| Check the test machinery itself | Deterministic local AAET calibration and review (below) | Whether the selected reference controls produced their declared outcomes |
| Evaluate an actual service or model | Approved test plan, configured native adapter where applicable, independent observations | Result for the specified target, task, agent, reader, input, environment and version only |
| Evaluate people's experience | [User evidence guide](../AAET_User_Evidence_Guide.md), appropriate consent and research design | What the actual evidence supports about people and the contexts sampled |
| Decide whether to release | Human-owned assessment, defect review, risk and release decision | A recorded scoped decision, not proof of WCAG or legal compliance |

Start with the [definition and selection guide](TEST_DEFINITIONS_AND_SELECTION.md). Keep the three methods distinct. Seven bounded 0.3 controls can be run; 44 proposals cannot. See [pilot 0.3](PILOT_03.md). Do not treat a matching message, correct final answer alone, or an absent observation as evidence of successful interaction. No test results or user data should be indexed as general guidance or made available to the model being assessed.

## 2. Review a local calibration report

Install the existing development requirements (including JSON Schema validation):

```sh
python -m pip install -r requirements-dev.txt
python aaet.py run --mode clean --repeat 3 --id I02 --id M01 --output baseline.json
python aaet_review.py inspect baseline.json
python aaet_review.py retest-plan baseline.json
```

`aaet_review.py` is a read-only, protocol-independent local interface. It takes reports from the existing unified runner; it does not run tests, open a browser, fetch URLs, write an issue, change a result or access a model. Run in a controlled workspace with output files outside public repository paths. Review output goes to standard output. Exit 0 means the **review operation succeeded**, not that a test passed; exit 2 means the review rejected the input. For the native calibration runner, exit 0/1/2 still means pass/fail/inconclusive or unavailable according to its original contract.

| Calibration mode | Expected native verdict | Interpretation when matched |
| --- | --- | --- |
| clean | PASS | The selected reference control accepted the positive fixture. |
| fault | FAIL | The selected reference control detected the induced discrepancy. |
| outage | INCONCLUSIVE | The selected reference control did not claim a result when evidence was unavailable. |

The review checks the combined report schema, checkout hashes, case selection and exclusion partitions, runner and declared dependency versions, reference identities, configured reader, native run/count consistency and exit codes. For 0.1 it also checks the full and (when present) selected contract digest. It rejects stale or malformed reports rather than treating them as passes; interpret historical reports in their original trusted checkout. A digest identifies bytes; it does not prove that the run happened, that the report was not forged, or that the collector was independent. The native 0.2 and 0.3 reports do not declare runtime versions. The combined report is version 1.2.0 with three partitions; review old versions with their original pinned checkout. Pilot 0.3 check-level verdicts are validated for native consistency without exposing original state.

For every executable case exactly one review state is reported:

| State | Meaning | Next action |
| --- | --- | --- |
| `as_expected` | Every observed repeat matches the mode's expected verdict | No discrepancy in those observed controls |
| `unexpected` | Stable verdict differs from expected control verdict | Investigate evaluator, fixture, observation or environment |
| `unstable` | Observed repeats have different verdicts | Investigate nondeterminism; do not select the favourable repeat |
| `runner_unavailable` | Selected but native report unavailable | Restore execution or evidence; no observed case verdict |
| `not_selected` | Outside this run selection | No result; later select if relevant |

A valid observed INCONCLUSIVE and an unavailable runner are distinct. Candidate proposal IDs remain separately identified. A reference fault detection is not a defect in a real product. Review results do not assign cause, accessibility severity or release status. Keep exact source report digests and JSON pointers; the output contains only the verdict and locator of each observed repeat, not native reasons, responses, expected values, fault details or raw observations. It remains operational metadata, not an answer key or an ingestion source.

## 3. Compare and plan a regression check

```sh
python aaet.py run --mode clean --repeat 3 --id I02 --id M01 --output followup.json
python aaet_review.py compare baseline.json followup.json
python aaet_review.py retest-plan followup.json
```

The comparison requires distinct reports with the same declared configuration: pinned registry, definitions and wrapper, runner/dependencies, mode, repeat count and exact selected cases. Available reported 0.1 runtime versions must agree. If these differ, or the same report is supplied twice, it is incomparable. A missing runner on either side is missing evidence, not improved performance. Instability requires review regardless of direction. New, persistent and cleared discrepancies apply only to the synthetic control. No change implies no claim about unselected tests, unsupported methods, product fixes or overall accessibility. Two reports with identical metadata do not prove identical execution infrastructure.

Retest plans contain exact executable IDs with discrepancies, instability or unavailable execution. They include the original report and configuration digests and proposed mode/repeats. Unselected and proposal IDs stay separate. If the plan has no IDs, do not call the runner with no IDs (that would select the whole suite). A human confirms selection, limits, environment and execution before a new run. The plan never executes itself.

For regression testing an actual product or across repository versions, do not force two incompatible calibration reports into this comparison. Review what changed in the definitions, task, target build, adapter, dependencies, environment and independent expected/observed evidence. Preserve the old record and create a new assessment for the new target/version. Match equivalent test context deliberately; say which checks were repeated, added, unavailable, changed or excluded. Retest fixed defects, surrounding task flows and wider areas affected by the change, and record evidence for each separate result. A real-service regression must come from comparable actual observations; a changed synthetic result is a calibration investigation.

## 4. Record evidence and results for an authorised product

Use the [assessment-record schema](../schemas/assessment-record.schema.json) with the [blank draft](examples/assessment-record-draft.json). The draft is a private-workspace template, not a sample of actual user research or a source of test answers. Copy it outside this repository. The record can be used for local testing, test management or later import into a separately authorised case management system.

1. Define the assessment reference, target version, approved scope and limitations. Identify planned requirements (canonical IDs, versioned standards or approved local requirements), tasks, intended outcomes, contexts, permitted actions and exclusions. Resolve AAET IDs with the registry, but include tests beyond AAET when needed. Every planned check has an assessment row, even if not evaluated. The record cannot check if the plan itself is complete.
2. Store evidence in an access-controlled system. Use an opaque reference, target version, context reference, observation time, method, observer reference, handling/consent/retention reference and limitations. Mark independence from the system being evaluated explicitly; an agent's self-report alone is not an independent observation. Synthetic reference evidence may inform calibration and setup, not establish actual product results. Never create participant evidence from personas, simulations or guesses. Participant-level research and segmentation require suitable consent, sampling, data governance and appropriate interpretation.
3. Separate machine observations of a service/agent from observations of human outcomes. For participant qualitative or quantitative research, follow the research guide and keep sample, method, uncertainty, actual user-stated needs and relevant limitations attached to the underlying evidence. Machine logs alone cannot establish satisfaction, comprehension, preference or a lived experience.
4. Review each assessment against its specific requirement, context and evidence. Record reviewer reference and rationale, retaining the underlying expectations and observations in the authorised evidence store.

| Result | Record when |
| --- | --- |
| pass | Independent product evidence supports the specific expected condition in that context |
| fail | Independent product evidence contradicts the condition |
| inconclusive | Evidence is missing, conflicting, insufficient or the method could not decide |
| not_evaluated | Not tested, not selected or no actual assessment run |
| not_applicable | A reviewer explains why the specific requirement does not apply; this is not a pass |

For a pass or fail, the checker requires at least one independent product evidence reference for that context; human-outcome results additionally require participant evidence. This checks declared metadata only, not the evidence content, statistical reliability, privacy, consent, collector independence or reviewer qualifications. Research may reveal limitations without establishing generalisable pass/fail results.

## 5. From findings to defects and retest

- **Evidence** is the record of an observation, measurement or source.
- **Assessment result** is a judgement against one stated requirement in a particular tested context.
- **Finding** is a reviewed description of an observed issue, possible risk, missing evidence or other relevant observation. Link it to the assessment(s); distinguish observed, potential and unknown impact. Do not infer disability, motivation, cause or human outcomes from a machine-only result.
- **Defect** is a confirmed failure requiring action in the defined scope. Link it to findings containing at least one failed assessment, identify a responsible role, and record proposed remediation and rationale in the authorised issue tracker. Do not turn an untested case, candidate or calibration discrepancy into a product defect.
- **Severity** expresses the seriousness of evidenced or potential impact, with the basis recorded; **priority** is the agreed order of work. Both are human-owned classifications. Use unassessed/unassigned until reviewed. Define the organisation's severity and priority rules in the scenario/test plan, considering functional needs, task criticality, alternatives, frequency, recoverability and uncertainty. Do not derive severity from a compliance label, number of occurrences or agent confidence alone.

Suggested flow: open finding -> reviewed disposition (open, linked defect, informational, or dismissed with rationale) -> defect open -> in progress -> ready for retest -> closed verified. A failed assessment stays in the record when fixed. A verified closure needs a separately recorded passing retest of every linked failed assessment, same requirement, context and measurement, with new, later independent evidence and a distinct source reference. For a changed product version, preserve the earlier issue and its evidence in the original record; link subsequent assessment records in the authorised issue tracker. This local single-version checker does not assert a cross-version closure. Avoid closing a defect simply because a developer reports a fix or because an unrelated test passed.

## 6. Support release decisions, do not make them

The person responsible for release reviews actual scope, evidence completeness, failures, unresolved findings/defects, inconclusive and not-evaluated checks, required manual and assistive-technology evaluation, human outcomes where relevant, and any applicable obligations. Keep records of residual risk, mitigations, owner, follow-up and decision rationale. A valid assessment document is not a release authorisation.

The four recorded decision states are `not_decided`, `hold`, `approved`, and `approved_with_exceptions`. The checker does not generate a decision. For the last two, it requires some positive independent product evidence, an explicit reviewer and decision time. Unqualified approval cannot contain unresolved assessments, open findings or open defects. An approval with exceptions requires a distinct, explicitly owned exception and follow-up for every unresolved item; known outstanding items remain visible. Exceptions are not passes and the checker cannot waive any legal or contractual obligation. Even a record with no listed gaps may have omitted scope, insufficient evidence or invalid reviewer authority.

```sh
python aaet_review.py management-review /path/to/private-assessment.json
```

Use the output to flag structural inconsistencies and outstanding item IDs for human review. The exit code only indicates whether the document passes schema and cross-reference checks. Keep the ledger private; do not put actual evidence, participant records or restricted operational details into GitHub, the RAG index, model prompts or a public MCP resource.

## 7. Contracts for later integration

| Read-only operation | Local interface | Schema |
| --- | --- | --- |
| Inspect native calibration | `inspect(report, source_sha256)` / `inspect` | [Input](../schemas/calibration-report.schema.json), [review](../schemas/calibration-review.schema.json) |
| Compare two checked calibration reviews | `compare(baseline, current)` / `compare` | [comparison](../schemas/calibration-comparison.schema.json) |
| Draft exact synthetic retest selection | `retest_plan(review)` / `retest-plan` | [plan](../schemas/calibration-retest-plan.schema.json) |
| Check a human-owned assessment record | `review_management(record, source_sha256)` / `management-review` | [record](../schemas/assessment-record.schema.json), [review](../schemas/assessment-record-review.schema.json) |

The CLI is the reference file interface. A future adapter should resolve opaque authorised report/record IDs to trusted storage, verify input bytes and use the checked projection returned by `inspect`; do not accept model-authored review objects as trusted comparison or retest inputs. `source_sha256` is the SHA-256 of exact input bytes (compute at the trust boundary). Use `read_json` for local strict JSON loading with bounded size and duplicate-key rejection. The output schemas describe the structures; passing schema validation alone is not evidence of authenticity. Enforce access classes, authorisation, target scope, retention, runtime isolation and permissions outside LLM prompts. Keep local comparison read-only and require explicit human approval for execution, issue creation, defect status changes or release decisions. No MCP server, SDK or deployment is supplied here.

## 8. Validate changes

Run `python aaet.py verify` and `python -m unittest discover -s tests` after installing development requirements. The review tests challenge incorrect/stale reports, false positive controls, missing data, unstable repeats, incompatible comparisons, synthetic evidence substitution, broken references, invalid closure and missing exceptions. They exercise fictional test records, not real people or products. Existing RAG sources and published retrieval results are unchanged; this integration guidance, JSON schemas, templates and generated results are outside the evidence allowlist.
