# Review package changes

## 1.0.0-review.5 — guidance-only Hugging Face sync

- Adds owner-requested weekly/manual publication of the two current review-profile guidance sources to the dedicated Hugging Face dataset. The exporter verifies committed profile membership and hashes and keeps review, authority and assessment-model exclusions with every record.
- Native definitions, answer keys, evaluator assets, historical benchmarks, test-manager records and private reports are excluded from the dataset. No production approval, assessment-model permission, new test or MCP deployment is introduced.
- Refreshes generated readiness and release fingerprints after the current README changed at commit 8a3dc0efe3d6e526bc555ea9e7407ceee0872944. The unchanged baseline failed its readiness check because of that README digest; the frozen compatibility and historical baselines are preserved.

## 1.0.0-review.4 — repository rename

- Current catalogue and definition manifest identify the repository without its trailing hyphen. Current GitHub destinations use that name.
- Exact historical AAET domain aliases resolve only to the already authorised locked domain. Duplicate aliases are rejected; citations preserve original scoped IDs and immutable source revisions.
- Clone/freshness URLs use the new name. Historical source selection, corpus bytes, locks, evidence anchors and recorded results remain unchanged. No server, new ingestion approval or test execution capability is introduced.

## 1.0.0-review.3 — human-readable rule catalogue

- Adds [AAET rule descriptions](../AAET_Rule_Descriptions.md): 43 executable pilot cases, 44 non-executable proposals grouped by original LGIR+S category, and 11 read-only review operations grouped by access class.
- Generates the Markdown reference from current metadata and independently maintained editorial descriptions; exact inventory, source fingerprints, links and drift are checked automatically.
- Adds navigation and versioned integrity coverage without changing canonical tests, existing schemas, operator permissions, RAG eligibility or historical benchmark locks. The new view and editorial records are not source candidates or assessed-model inputs.

## 1.0.0-review.2 — repository consolidation

- Removes six superseded, reproducible output snapshots from the current tree; the exact previously published bytes remain in Git history.
- Consolidates agent, retrieval and integration navigation by task rather than implementation batch. The guidance-only review profile takes precedence over the frozen benchmark source selection.
- Retains the native fault report required to generate the catalogue, all current executable definitions, frozen benchmark inputs and regression floors, existing schemas and permissions. No test, proposal, contract version or source eligibility changes.

### Historical output index

The links below identify the original results at the preceding merged release revision. They are not current test evidence, source candidates or assessed-model inputs. Reproduce a result with its documented matching revision, configuration and command; do not treat these old snapshots as current measurements.

| Historical output | Exact archived file | Bytes |
| --- | --- | ---: |
| Earlier clean combined calibration output | [clean.json](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/blob/24e789da453f989afc69708eca96621b0942b930/examples/clean.json) | 135,372 |
| Earlier outage combined calibration output | [outage.json](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/blob/24e789da453f989afc69708eca96621b0942b930/examples/outage.json) | 6,897 |
| Local v2 retrieval evaluation | [eval_v2_results.json](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/eval_v2_results.json) | 222,634 |
| Optional semantic trial | [semantic_trial_results.json](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/semantic_trial_results.json) | 64,193 |
| 19-domain benchmark results | [results.json](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/federated/baseline_19/results.json) | 123,184 |
| 19-to-20-domain comparison | [comparison_19_to_20.json](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/blob/24e789da453f989afc69708eca96621b0942b930/RAG%20Server%20Documentation/federated/comparison_19_to_20.json) | 42,570 |

## 1.0.0-review.1 — first versioned handoff candidate

- Consolidates the original prescribed-route, synthetic-trace and graph/state methods in one review catalogue (87 records; 43 executable and 44 candidates).
- Carries forward test definition/selection metadata, calibration review, test-management contracts, provisional functional requirement associations, and the cross-repository benchmark and evidence assurance experiments.
- Includes the separately validated synthetic real-Chromium browser assurance gate (112 observations) from Batch 7.
- Distinguishes four exact profiles: current guidance-only retrieval candidates, assisting-agent planning guidance, authorised test-manager metadata and isolated evaluator dependencies.
- Preserves 20 pre-existing schema/operation contract files byte-for-byte. The two new version-1.0.0 release schemas do not alter native or integration contracts.
- Keeps earlier local and 20-repository benchmark generations immutable. The root README changes to describe the current package; the original README locator is retained only at the historical source pin.
- Replaces weekly automatic refresh proposals with read-only freshness and public-HEAD monitoring. Changes require a reviewed version; no deployment or source-lock movement.

This is a review candidate. A trusted immutable Git revision must be selected after review; no production approval, new live service, real model assessment, new native report export, or MCP server is supplied.
