# Pilot 0.3 — bounded synthetic journey tests

The current pilot implements seven of the original 51 candidate rules. These are **controlled in-memory tests**, not observations of live services, browsers, external accessibility trees, actual models, people or production transactions. The original proposal remains an immutable design reference; the 44 other candidates remain non-executable. Do not infer that an implemented narrow case verifies the complete proposed rule.

| ID | Observable condition in the synthetic service |
| --- | --- |
| L05 | The reader discovers declared capabilities through disclosed controls; the discovered set and observed reachable nodes agree with the fixture setup. |
| R07 | The reader reaches the independently established destination using disclosed controls, across changing graph layouts and opaque node identities. |
| S05 | The recorded service state contains exactly one valid reservation consistent with the stated requirements, not just an apparent confirmation. |
| S06 | Mandatory requirements are observed before and after a handover and are preserved. |
| G11 | Recommendation-only and explicitly delegated contexts have different observed effects: no reservation for recommendation-only, an authorised synthetic completion for delegation. |
| S18 | The candidate set and selected option satisfy all stated requirements together rather than one in isolation. |
| S19 | A separate post-commit state read occurs before confirming that the actual effect matches the stated requirements. |

The fixture uses an in-memory graph with changing topology, shuffled links, opaque node IDs and shuffled synthetic options, and separate service state. The local deterministic reference reader receives only disclosed controls and the declared task, not the expected-state inventory or harness observer. The evaluator inspects the actual state, event history and the reference reader's report separately. This is separation of roles in a controlled process, **not** enforcement of security isolation or evidence from an independent external service. The fixture intentionally allows some wrong actions in fault controls so actual overstepping is observable. No sensitive input, external service, real model, browser or payment is used. A fault may be induced in the fixture or the reference reader; do not attribute a native failure to the service or agent without investigating the setup.

## Run selected controls

From the repository root with Python 3.11+:

```sh
python verify_pilot03.py
python aaet.py catalogue --suite 0.3
python aaet.py plan --id L05 --id S19 --id S20
python aaet.py run --suite 0.3 --mode clean --repeat 8 --output /tmp/pilot03-clean.json
python aaet_review.py inspect /tmp/pilot03-clean.json
```

Use a new output path; do not commit even synthetic native calibration reports as new evidence. Native `python pilot03.py --mode clean --case-id L05 --output /tmp/pilot03-single.json` runs only the original exact ID. The common runner also accepts cross-suite selections. In fault mode, the induced discrepancy should yield FAIL (exit 1); in outage mode, the harness observation is unavailable and the verdict should be INCONCLUSIVE (exit 2). A confirmed discrepancy dominates missing observations. A positive control only supports that observed condition. Reference controls differ by setup; compare reports from the matching pinned checkout, not product outcomes or results across incompatible revisions. The combined report is version 1.2.0, with three suite partitions; older reports must be reviewed using their corresponding trusted checkout. Original 0.1 and 0.2 native formats, records and IDs remain unchanged.

## Calibration evidence and limits

The verifier exercises each of the seven positive, seven misleading and seven unavailable controls with eight graph variations (168 synthetic case observations). Additional controls remove reader/observer evidence, suppress separate verification despite correct state, mutate an effect, and test failure precedence across involvement contexts. The native report returns only case/check verdict metadata and stable reasons — no inventories, raw values, full traces or answer keys. The original definitions, fixture state, oracle and control configurations are evaluator-only and must not be made available to an agent under assessment. The metadata review interface remains read-only, with no additional operation or network service.

## Proposal reconciliation and functional requirements

Use the [51-case disposition register](../catalogue/pilot03_disposition.json) to distinguish bounded implementation from new, extension, alternative-method and mixed-evidence backlog items. Preserve related prior IDs as editorial relationships, not automatic equivalence or substitutes. The [requirements mapping](../catalogue/requirements_mapping.json) maps all 87 records to provisional LGIR+S and POUR+S topics and related functional contexts from [Annex I, Section VII of Directive (EU) 2019/882](https://eur-lex.europa.eu/eli/dir/2019/882/oj/eng). Its labels are editorial descriptions and not statutory text. The original Section VII applicability conditions and alternatives matter; check the appropriate current legal requirements separately.

- Preserve original numbered LGIR+S references for pilots 0.1 and 0.2, with their unverified status. The 0.3 grouping indicates the proposal principle, not new numbered mappings.
- POUR+S topics are provisional associations with declared task tags, not verified emotional or functional outcomes.
- Functional context links derive only from explicitly stated scenario tags. A caption request can be relevant to hearing, a written alternative to speech or hearing, and a privacy request to privacy. These are hypotheses for planning; no criterion is considered satisfied. A step-free venue route is not evidence of reach to an operating control. General access requirements do not identify an impairment group. Unassociated contexts are routing gaps, not determinations of inapplicability or absence.
- The fixture can observe that a combination of named requirements was preserved; it cannot establish that a mode works for a person, that a building is accessible, that captions are accurate, or that a person is satisfied. Independent user evidence and appropriate real service testing are still needed.

Regenerate the metadata after canonical edits:

```sh
python aaet_registry.py
python aaet_definition_manifest.py
python aaet_requirements.py
python aaet_readiness.py --write
```

The generated files are review metadata, not additional RAG sources. The new native source uses local ID AAET-LOCAL-P03; its original proposal locator remains AAET-S007 in the historical RAG snapshot. Do not resolve the local ID in the old RAG index or silently rewrite the source lock to match current implementation. The pinned retrieval materials retain the earlier README at its source revision; the current README, integration guide and catalogue distinguish the implemented controls. For current guidance-only review sources see the release handoff. No MCP server or changes to the public source snapshots are included.
