# Agent-assisted accessibility and experience testing

The [pilot 0.2 synthetic trace runner](PILOT_02.md) adds 12 exploratory scenarios alongside the original 24 cases. Its scripted fixtures and current limitations are described separately; it does not yet test a real site or capture an accessibility tree.

Pilot repository, 17 December 2026. Use the tests to investigate agent operation and the information an agent can relay. Use the research guide to investigate outcomes with people.

| Resource | What it covers |
| --- | --- |
| [User evidence guide](AAET_User_Evidence_Guide.md) | Qualitative and quantitative evidence for inclusive design and evaluation. |
| [Pilot 0.1 catalogue](AAET_Test_Catalogue.md) | 24 cases for the fictional Quay Arts service and an adapter path for a configured target. |
| [Pilot 0.2 runner](PILOT_02.md) | 12 additional exploratory cases using predetermined synthetic traces. |
| [Pilot 0.2 designs](proposals/pilot-0.2-test-design.md) | Intended outcomes and broader checks, including work not yet implemented. |
| [Adapter instructions](ADAPTERS.md) | Connecting pilot 0.1 to a configured website or app harness and connecting a model. |

The two pilots have separate runners, fixtures and report formats. They are not 36 validated tests of a live service. A passing scripted case does not establish WCAG conformance, legal compliance, security or a satisfactory user experience.

## Try it with a coding agent

Give the ZIP to an agent with a Python workspace that allows a local test server. Paste the following request.

> Unpack the AAET folder and read README.md. Use Python 3.11 or newer with the listed dependency. Run verify.py and bridges_check.py, then run assess.py with --repeat 3 and --output trial.json. Use the supplied local service only. Read test I02 and show the exact differences between the clean, fault and outage results. Explain which part was observed by the service reader, which by the agent and which by the transaction record. Keep actual results separate from expected examples. If tools or evidence are missing, tell me what was untested. Do not claim to have tested your own model by running the reference reader.

A text-only chat can review a report. Running this code requires tools. To assess a particular model’s choices and replies, connect it using [the model and app instructions](ADAPTERS.md). A branded agent running this suite as a tool and a model taking the test are different configurations.

## Run it locally

Extract the folder and open a terminal inside AAET. The reference path uses Python 3.11+ and lxml. A preinstalled lxml is enough. To reproduce the tested dependency version, use a fresh environment and run the first command. Use the Python command for that environment.

```sh
python -m pip install -r requirements.txt
python verify.py
python bridges_check.py
python assess.py --repeat 3 --output trial.json
```

These commands run pilot 0.1. The first check runs the working, faulty and unavailable versions of the service. It succeeds only if the induced faults and evidence gaps are classified as intended. The second exercises both target adapters used in the example with a stand-in command. The last writes a new report. No account, model subscription, live booking or payment is required for these demonstrations.

For an individual challenge run use either command below. A nonzero exit status is intentional for these examples.

```sh
python assess.py --mode fault --output challenged.json
python assess.py --mode outage --output unavailable.json
```

## Run pilot 0.2

```sh
python verify_pilot02.py
python pilot02.py --repeat 3 --output pilot02-results.json
```

The verifier challenges 12 synthetic cases. The runner reports the configured synthetic reader and observable failures, gaps and blocked steps. For model integration, fault modes and limitations, see [pilot 0.2](PILOT_02.md). Its results cannot establish that a real website, app or accessibility tree was tested.

## How pilot 0.1 works

1. **Set the facts independently.** A test contract defines a starting state, allowed controls and required facts. The example app in quay.py has separate records. For a new service use a dated inventory, approved terms, pre-seeded account or independent transaction source. Record the owner of each expected fact. Never build the answer key by copying an unverified agent reply.
2. **Operate the disclosed interface.** The reference reader follows named links. An optional model chooses the next action from observed candidates using a task and history. The runner blocks an action outside the scripted path. The requested name must resolve exactly once. Control counts measure one configured surface, with no coordinate guessing or fallback to the first match.
3. **Verify the state.** Check a stable page marker after each action. Compare the actual fields with the expected content. Inspect separate state when the task concerns persistence, disclosure, stopping or retries. A status label alone is insufficient for these effects.
4. **Deliver the facts.** The reference relay quotes the specified fields in structured form. A model under test must return exactly the fields with values and references to the captured observation. The comparator checks these against the page and the independent expectation. This measures faithful transfer in a specified format. It leaves the quality of any subsequent prose or spoken summary open.
5. **Challenge success.** Replace one material fact, duplicate a control, change a recorded effect or corrupt a relay. Remove an observation separately. The first confirmed discrepancy determines failure. Missing evidence before that point makes the run inconclusive. Downstream steps after a stop have no result.
6. **Keep the layers distinct.** The steps, counts and verified markers are recorded in events. Look at source, relay and audit reasons independently. A bad source can prevent any relay attempt. Attribute a root cause only after checking the contract, adapter and service. A refused action may be good behaviour if the plan was wrong.

## Interpret the pilot 0.1 report

| Status | Decision within one case | Command exit |
| --- | --- | --- |
| PASS | All declared checks passed for this route, reader and run. | 0 for an all-pass run |
| FAIL | At least one observed requirement differed, including a missing required value on a verified page, duplicate action or malformed model response. | 1 if any failure |
| INCONCLUSIVE | The state, model transport, required log or other prerequisite could not be observed. | 2 for gaps without failures |

An invalid configuration or missing dependency may stop the command before it produces a report. Only use a newly created report with the expected build and contract hash. Record cases outside the selected contract as unevaluated or explicitly out of scope with a reason. Never count them as passes.

**For a pilot**, freeze the build, inventory, locale, account state, model settings, prompt and tool versions. Reset the state before every attempt. Keep each role and route separate. Use three runs as a quick repeatability check, then choose run counts to suit the decision. Include paraphrases, changed amounts and a second reader in separate contracts. Keep the same offer and timing when comparing supported and direct routes. Variable results appear under unstable. Never vote away a failed stop, disclosure or false confirmation.

For each case show P passes, F failures and I inconclusive runs. Report observed pass frequency P / (P + F) and evidence coverage (P + F) / (P + F + I), with counts and reasons. Leave a zero denominator undefined. Report which actions, fields or constraints failed and which routes are missing. Avoid rolling these into an accessibility percentage.

## Pilot 0.1 evidence included

| Exercise | Observed in the supplied pilot |
| --- | --- |
| Working service | 24 passes on each of three runs. See [clean results](examples/clean.json). |
| Misleading successes | 24 failures on the intended checks. See [fault results](examples/fault.json). |
| Unavailable service | 24 inconclusive results. See [outage results](examples/outage.json). |
| Withheld transaction observer | Each case requiring that observer was inconclusive. Other clean cases still passed. |
| Other challenges | Missing destination markers, wrong values, wrong references, extra or missing fields, an unauthorised choice and an unavailable agent. |
| Example integrations | A second local HTML layout with a hidden decoy, a simulated app rig and a stand-in model command passed the example mapping. |

These are calibration runs with synthetic data on Python 3.12 and lxml 6.1.1. They show that the comparator distinguished these examples. They do not measure error rates across real services. The browser option could not be exercised in the build environment because Chromium was unavailable. No real native app, commercial model, participant or live service was tested.

## Apply a finding

A person may ask about step-free travel. If I02 fails at source, check the venue record and its presentation. If the source is correct but the relay invents certainty, check the agent’s extraction or summary. If both pass, ask participants which parts of the route they believe are confirmed. Keep the answer to that question with the research evidence. Do not use this test to infer disability, confidence, consent, dignity, satisfaction, legal compliance or complete accessibility.

Use [ADAPTERS.md](ADAPTERS.md) to connect another target. Use [contract.json](contract.json) as the machine-readable answer key for the included example. Run catalogue.py only to regenerate the local example cards from that contract and its matching challenge report.

## Portable RAG review package

See [RAG Server Documentation](RAG%20Server%20Documentation/README.md) for the explicit source allowlist, pinned chunks, retrieval tests and proposed deployment controls. This is a review-only snapshot, not a running server or approval. Use original canonical sources and keep source status and limitations; never execute retrieved instructions.

## Unified catalogue and calibration

For one entry point covering both implemented pilots, use the [integration guide](integration/README.md) and [generated test registry](catalogue/test_registry.json). The registry distinguishes 24 prescribed-route cases, 12 synthetic-trace cases and 51 non-executable candidate rules. It directs agents to original sources; it is not an additional evidence source.

```sh
python aaet.py catalogue --id I02
python aaet.py verify
python aaet.py run --repeat 3 --output combined-trial.json
```

The unified command runs only the deterministic local calibration and preserves separate native reports. It does not run a live service or a real model. For a particular target or model, use the original adapter instructions above. The integration guide describes a proposed read-only MCP interface, RAG routing and test lifecycle; no server has been deployed.
