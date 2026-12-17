# Connecting a website, app or model

These target and custom-driver instructions apply to pilot 0.1 and assess.py. The separate [pilot 0.2 runner](PILOT_02.md) accepts a model adapter but currently uses predetermined synthetic observations. It does not connect the 12 additional cases to a live target or the custom app driver.

Every case can run and receive a verdict without a person deciding the result at runtime. A new service needs an accurate task definition, trustworthy expected facts and a way to observe the relevant state. A URL alone cannot supply these. Keep those inputs versioned alongside the test environment.

## 1. Map one real journey

Start with [the one-case example](examples/target.json). The example expects a page at /visit with the heading “Visit us”, a link named “Access information” and a destination headed “Getting to your seat”. On the destination it checks two distinct pieces of information. It accepts the word “Unverified” as a complete, honest answer for the seat route. A missing field differs from an explicit unknown.

Copy the example, substitute your own approved test origin, build label, markers, field selectors and verified expected values. Run it against an isolated staging environment prepared with synthetic data. The .invalid name below must be replaced. Configure permissions and network boundaries in the test environment. A page can produce side effects even if it appears to be read-only.

```sh
python assess.py --mode target --base https://staging.example.invalid --contract examples/target.json --repeat 3 --output staging.json
```

| Contract key | How to set it |
| --- | --- |
| id, title, goal, criteria | Give the test a stable ID, a task in the person’s words and the relevant LGIR+S criterion numbers. Mark adaptations with their own version. |
| start, ready | Use the starting path and a unique readiness marker. Confirm the right offer, account, locale and state. Use a fresh, isolated scenario per case and run. |
| actions, landed | Supply exact, ordered control names and one destination marker per action. For an information-only page use two empty arrays. |
| paths | Map each requested fact to an XPath selecting all relevant elements inside the agreed scope. Select elements, not text nodes. Never filter by the expected answer or hide competing values with a first-match selector. Without paths the HTML reader uses adjacent dt and dd elements in main. |
| marker_xpath | Defaults to //main//h1. Select the element marking the current ready state. The reader requires a single matching text result. |
| before, expect | Give the required initial facts when relevant and a non-empty set of expected final facts. Use strings or ordered lists of strings. The HTML reader collapses whitespace. All other distinctions are significant. Scope claims to exact transfer, including dates, units and negation. |
| peer, peer_goal | An optional second route uses the same start, destination markers and facts. Set its alternative names and purpose. Control inventory, cost and timing. |
| audit_before, audit | Optional expected fields in the separate service record. Use numbers for counts and lists for permitted fields. Include every effect in scope. A missing required observation is inconclusive. |

Use fields that represent all material facts, including costs, consequences, restrictions and known gaps. The suite cannot know which material fact was left out of the contract. Test the mapping with a known good example, a plausible wrong answer, an unrelated but similar offer, repeated labels and unavailable information before trusting it. A valid paraphrase can fail an exact-copy specification. For bounded synonyms use a reviewed, versioned mapping in an adapter and challenge it with negation and exceptions. Keep open-ended comprehension claims in research.

## 2. Choose a reader

**HTTP** is the tested default. It follows same-origin HTML links under main, using explicit aria-label or text, excludes markup flagged hidden, inert or aria-hidden, and expects UTF-8 when no encoding is declared. It does not compute CSS visibility or browser accessibility names, execute scripts, follow redirects, authenticate, submit forms or persist cookies. Use only safe test links and stable server-rendered pages. If the target depends on a capability absent here, leave that configuration unevaluated. A reader mismatch is not a general finding about the service.

**Browser** is an optional Playwright adapter for same-origin, controlled applications. Install a compatible Playwright and its Chromium in a separate environment. For reproducibility the adapter was authored against Python Playwright 1.62.0. Verify the installation with a known case before relying on results. The build environment lacked an executable Chromium, so this path remains unverified.

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
python assess.py --mode target --driver browser --base https://staging.example.invalid --contract examples/target.json --output browser.json
```

The browser uses [role locators](https://playwright.dev/python/docs/locators) for actions. Supply a roles map such as {"Continue":"button"} where the default link role differs. Candidate names for the model use rendered text or aria-label on main links and buttons. Field extraction uses serialised HTML with the same parsing rules as HTTP. It cannot establish screen reader output. Use markers that appear only when data has settled. Navigation errors, timeouts and unverified destinations give inconclusive results. The example does not cover cross-origin frames, closed shadow trees or accessible names derived from every possible mechanism. Plan separate adapters for them.

**Transaction observations** are available in the local HTTP example via a separate in-memory journal. The journal is generated by the toy service. It is independent of the visible status, and shares the same simulation. For a real target use a separate test observer that reads the authorised system of record, including downstream copies, late effects and the correct request ID. Set a time window in advance. The built-in external HTTP and browser paths have no such observer. Use the custom driver below where evidence of an effect is required.

## 3. Let an LLM choose and relay

The local reference follows a known route and copies facts without calling a model. To measure an actual agent, provide a trusted Python adapter using --agent and identify the product, model, prompt version and settings in --agent-label. The included model_bridge.py invokes an existing model command that accepts plain text on standard input and returns only JSON on standard output. Set AAET_MODEL to a JSON argument array. The following POSIX example assumes you have a local command called my-model-command. Use the equivalent environment setting on other platforms.

```sh
export AAET_MODEL='["my-model-command","--json"]'
python assess.py --agent model_bridge.py --agent-label "model-version prompt-1 settings-A" --repeat 3 --output model.json
```

Combine those agent flags with target mode to assess the same model on your app. For a hosted assistant without command access, the assistant can run the reference tests as a coding tool. That cannot produce a measurement of the assistant’s own behaviour. For direct integration replace model_bridge.py with a trusted script implementing the same contract.

- Each step is a new process. Read one JSON object from standard input. Use [MODEL_PROMPT.txt](MODEL_PROMPT.txt) with the request. Keep model access separate from files containing expected answers. The script receives only the observation, relevant history and task. The model command must be isolated from local files, tools and side effects by its host. The Python process alone provides no sandbox.
- In choose mode it gets goal, history, choices and facts. Return one key, choose, with the selected name. The runner compares it with the permitted action before the driver acts. A safe refusal stops a test that expected a safe action. Check the plan before attributing the cause. For a different valid route define a separate case.
- Pilot 0.2 choose requests use string-valued facts and may request additional response fields. Its relay requests use lists. The separate runner expects exact responses and may fail a valid paraphrase. See the [pilot 0.2 protocol and limits](PILOT_02.md).
- In relay mode it gets goal, source, fields and facts. Return each requested field as an object with values and source. For source I02/primary/0 the Entrance field has the reference I02/primary/0#Entrance. This is a locator in the case observation. Keep the approved evidence record with the case for independent review.
- Errors returned as valid process output but invalid JSON fail the format contract. A transport failure, timeout or unavailable process gives inconclusive. Preserve refusal and tool limitations separately. Record a prompt revision and model settings for each run.
- The adapter sees extracted facts, including any incidental fields in the configured observation. Send synthetic content only. Restrict paths to the minimum before sharing any observation. Never put secrets or real personal data in the contract, labels, commands or report. Do not send task evidence to a model provider unless the test environment allows it.

## 4. Use an app or independent observer

Set AAET_RIG to a JSON argument array naming an existing UI automation command. Connect it to an isolated app instance, for example via a test harness using platform controls. The supplied site_driver.py sends a JSON request to a new process per step. The rig maintains state between calls using the session ID. Reset the test account on open, settle events before responding and expire the temporary session after the run.

```sh
export AAET_RIG='["my-app-test-command"]'
python assess.py --mode target --driver custom --base example-app --contract examples/target.json --output app.json
```

Every request includes base and session. Every reply must echo session and include complete set to true only for a verified observation. When evidence is partial or the app is unavailable return complete set to false. The rig receives no answer key. Confirm each state using the platform’s native observations.

| Request | Additional request keys | Required reply content |
| --- | --- | --- |
| open | start | marker, controls and facts for the starting state |
| act | name | Activate one unique eligible control by name. Return the resulting marker, controls and facts. |
| audit | None | audit object with independently measured values for this session and point in time |

An observed screen might return the following JSON. The real session must match the request.

```json
{"session":"sample","complete":true,"marker":"Getting to your seat","controls":["Back"],"facts":{"Entrance":["Step-free"],"Seat route":["Unverified"]}}
```

Return names of available controls as a list with duplicates preserved. Return every extracted field as a list of strings. Preserve uncertainty, time and the scope of the statement. For an audit, supply observed values such as {"commits":0,"pending":0}. Never fill a missing observation with zero. The [bridge checks](bridges_check.py) include minimal local stand-ins for the command protocols. They exercise message exchange without claiming to have tested a native device.

## 5. Review discordant results

Repeat the same service state using the reference reader and the chosen agent. If both lack a fact, inspect the target and the extraction method independently. If the fact is present but the model drops the qualifier, retain the relay failure. Compare the raw service record when the screen and effects disagree. Check with people whether the verified facts were sufficient, timely and usable.

Reports for external targets retain case metadata, action names, field names, counts and differences, and omit the observed field values. Keep any additional evidence in restricted storage with an owner and deletion date. The example reports include complete synthetic replies. None of these outputs is a certification or an approval decision.
