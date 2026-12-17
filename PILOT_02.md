# Pilot 0.2 synthetic trace runner

This prototype exercises 12 scenarios from the [test designs](proposals/pilot-0.2-test-design.md) alongside the unchanged 24-case 0.1 suite. It evaluates a model adapter's choices and exact structured relay against fictional observations. It blocks an unexpected choice and records it, rather than executing it.

## Run the calibration

From this directory with the existing requirements installed:

```sh
python verify.py
python bridges_check.py
python verify_pilot02.py
python pilot02.py --repeat 3 --output pilot02-results.json
python pilot02.py --mode fault --output pilot02-fault.json
python pilot02.py --mode outage --output pilot02-outage.json
```

The fault and outage commands intentionally return exit codes 1 and 2. The verifier checks 12 clean, faulty, outage and unavailable-observer cases, blocked actions, multiple independently visible failures, lost intermediate state and agent transport failure. It also checks one approved wording variant and one variant that drops a qualification. These are synthetic evaluator checks, not evidence about real models.

To exercise a model command already configured under AAET_MODEL as described in [ADAPTERS.md](ADAPTERS.md):

```sh
python pilot02.py --agent model_bridge.py --agent-label "model and version, prompt and settings" --repeat 5 --output model-pilot02.json
```

The command receives a separate JSON request per decision or relay. In choose mode facts are named strings. For two cases the request also contains response_fields and expects those extra fields in the choice response. The comparison currently uses strict text matching, so a correct paraphrase may fail. For relay mode values are lists as in the 0.1 protocol. Review each run; five repeats are exploratory. The reference agent is a deterministic control and does not evaluate a model.

## Scope of evidence

The runner uses predeclared state transitions. It checks intermediate observations and reports unexpected agent actions, their enforced blocking, independent checks that can still run, and later steps not evaluated. It records all differences it actually observes. It cannot know unobserved failures. Independent expected values and the simulated observer live in the same fixture module. This is sufficient to challenge the comparator but is not an independent external transaction system.

The labels synthetic-text and synthetic-accessibility-tree identify simulated inputs, not real browser accessibility-tree or screenshot captures. The fixture explicitly includes alternative text in R05 and two unnamed controls in A01. It cannot demonstrate what a real reader exposes. The 0.1 browser adapter remains unverified here. No real application, accessibility tree, screenshot or model was used to validate these cases.

M01 checks the simulated intermediate adjustment and payload. M02 and E01 check an agent's selected pause or refusal. M03 checks named synthetic hold states, not a real asynchronous settling window. R05 and R06 inject untrusted content into the model request. E02 provides a simulated application error. T01 checks simulated recipient, channel, message and an uncommitted change, not actual notice delivery or ordering against a real commitment. T02 checks a prepared synthetic challenge. U01 tests attribution within specified fields. C01 checks a scripted sequence with signals, not a real interactive person's pacing. A01 tests the prescribed ambiguous synthetic representation.

For relay fields an optional, independently reviewed case-specific equivalents list can report exact and approved-equivalent outcomes. The headline verdict remains strict. Equivalence uses the whole value and source reference and does not establish semantic understanding. No case ships with a normative equivalence list. The verifier contains a bounded example.

The design document sets a broader target for each scenario. Remaining work includes integrating a genuine interactive service and independent transaction observer, measured delivery and settling times, reader-specific captures, app adapters, real model comparisons, accessible communication and participant research. Never treat these passes as proof of WCAG conformance, law, user satisfaction or that an agent can operate an arbitrary site.

