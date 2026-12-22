# Batch 7 — automated browser and interface assurance

This is a **separate evaluator calibration gate**, not a new set of product test IDs, a WCAG assessment, or an MCP operation. It strengthens confidence in the measurement method before assessing a real service, model or user experience. The 43 executable catalogue cases and 44 remaining proposals retain their existing definitions, evidence requirements and statuses. The original pilots and native report formats are unchanged.

## Methods exercised

The local fictional service provides a server-rendered peer and an interactive browser interface. The evaluator compares observations against the independent fixture setup, not against an agent's claim or against each other alone.

- **HTTP:** the original HTML reader reads the server-rendered peer through a loopback HTTP server.
- **Rendered DOM:** a real headless Chromium browser identifies the exact role/name control, checks visibility and enabled state, clicks once, waits for the fixture's synchronous readiness marker, and reads the visible content. A correct-looking string in hidden markup does not establish a visible result.
- **Browser accessibility tree:** Chromium DevTools Protocol (CDP) observes role, computed name, disabled property and the status region's accessible static text; the DOM backend node ID associates the observation with the intended element. The evaluator does not infer exposure from an HTML attribute alone. Inline text box duplicates are excluded.
- **Stand-in reader:** a deterministic reader relays the currently rendered information. It can lose one or both read attempts, or give an incorrect reply. A bounded retry repeats a safe read, never the activation. This is a simulated reader failure, not a commercial model evaluation or general agent recovery policy.
- **Cross-interface:** matching peer and browser information is checked for equivalence and separately against fixture state. Agreement on the same incorrect information cannot pass. The existing Pilot 0.1 HTTP and browser adapters are also run on one simple server-rendered peer to verify parity within their documented shared scope.

All fixture pages are created in memory, served on an ephemeral loopback port, and limited to two local GET paths. The browser has a fresh context for each trial, blocked service workers, disabled downloads and a request route allowlist. No arbitrary external target, authentication, real bookings or user data is involved. These controls are not a general-purpose security sandbox.

## Challenge the measurement

The fixed calibration matrix uses 14 conditions, four fixture variations and two repeats (112 trial observations if all are executed).

| Condition group | Observable coverage in this gate |
| --- | --- |
| Valid synthetic service and irrelevant hidden decoys | Correct rendering and exposure; avoid false alarms. |
| Visually hidden, accessibility-tree hidden, misnamed or disabled required content/control | Detect deficiencies even if the markup or displayed label looks correct. |
| Browser-only drift, peer-only drift, shared incorrect state | Detect divergence and shared errors independently of reader agreement. |
| Misleading relay | Separate a correct service observation from the stand-in's incorrect claim. |
| Missing ready state or withheld AX observation | Preserve missing evidence as inconclusive; do not guess an outcome. |
| Transient and persistent reader outages | Check at most one retry of reading and no repeated activation; the recovered reader needs a fresh observation. |
| Known visible-state defect with withheld AX observation | Preserve the established mismatch despite missing other evidence. |

The gate checks the expected aggregate **and** the relevant individual check outcomes, not simply whether some unrelated assertion failed. It compares complete status vectors and retry/activation counts across repeated runs. Any unexpected outcome, changed vector or missing browser runtime fails the gate. A confirmed mismatch takes precedence over an unavailable observation; all declared checks must pass for a positive verdict. Browser setup and missing evidence never become a recorded pass. The simulated AX outage deliberately withholds a real observer's result rather than claiming Chromium failed.

The normal Python unit tests also exercise identity matching, malformed/missing AX graphs, visibility versus missing observation, false agreement, bounded retry, loopback HTTP fixtures and rejection of a wrong failure reason or unstable result. Those tests use small synthetic AX structures; they do **not** replace the real-browser job.

## Execute locally or in CI

Use an operator-controlled test environment, Python 3.11+, and the pinned browser dependency. On supported systems:

```sh
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
python -m unittest discover -s tests -p test_browser_assurance.py
python browser_assurance.py
```

On Linux where browser system dependencies are not installed, use `python -m playwright install --with-deps chromium` in an authorised disposable environment. The dedicated [GitHub Actions job](../.github/workflows/browser-assurance.yml) installs the pinned Playwright dependency and its matching Chromium, runs the unit tests and executes the real browser gate. Installation or launch failure fails the job; it must not be silently skipped. The core CI job remains browser-independent.

The entry point prints aggregate verdict counts and the browser/runtime versions. Unexpected controls print only identifiers and verdict metadata. No raw page content, AX trees, reader responses, answers, fixture data, report artifacts or model credentials are written or uploaded. Do not index the evaluator, code, challenge matrix, outputs or this operational guide as general RAG knowledge. Keep them away from the agent under assessment.

## What remains untested

This is one Chromium engine and a bounded, synthetic, synchronous HTML/JavaScript interface. Computed Chromium AX data is **not** screen reader output, a guarantee of keyboard accessibility, or evidence of an actual disabled person's experience. It does not cover native applications, other browser engines, cross-origin frames, shadow trees, dynamic loading races, real authentication, production transactions, all CSS visibility behaviours, every accessible-name calculation, or all pilot IDs. The original Pilot 0.1 browser adapter still uses serialised HTML for fields within its documented limits; this gate is an independent method, not a replacement for that adapter.

No commercial model adapter or real target is configured, and no manual testing is required to execute this batch. Model, target, deployment, assistive technology and human outcome evaluation need separate authorised evidence. This gate does not establish legal conformance, real-service equivalence, or release approval. No new MCP capability or server is implemented.
