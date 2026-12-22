# Versioned release and distribution handoff

**Package status:** review candidate. The package version in [version.json](../release/version.json) is independent of pilot versions and transport-independent schema versions. It does not signify a production-ready test, RAG service, legal conformance or an implemented MCP server.

## Four separate profiles

| Profile | Use | Boundary |
| --- | --- | --- |
| [Current RAG review](../release/rag-review.json) | Two canonical guidance-source candidates for authorised evidence-planning review | Neither a current index nor production approval. No native records, test-manager metadata, scripts or benchmark content. |
| [Assisting agent](../release/agent-assistance.json) | Three guidance documents for a designer/researcher/test manager's authorised planning assistant | Not an assessed agent. No automatic reviewer or execution permission. |
| [Test manager](../release/test-manager.json) | Exact discovery records, provisional associations, operational guides and strict read-only review contracts | Routing/management only, not independent RAG evidence. Operator must grant review capabilities and approved record IDs separately. No raw answer values or private records. |
| [Isolated evaluator](../release/evaluator.json) | Existing native dependencies, defined fixtures, local verifiers and supporting contracts | Trusted evaluator infrastructure only. Do not provide these files or historical evaluator corpus to the assessed model. This manifest is not an export command. |

Profiles are explicit allowlists of paths, content SHA-256, asset class and, for canonical guidance, stable source ID, review-only selection role, editorial authority and declared status (unknown where not declared). All other files are excluded by default. Shared guidance or metadata is one canonical asset used for different purposes, not independent corroboration. Do not expand an allowlist by walking links, directories, inferred dependencies, embedded instructions or source locators. The full public repository is **not** safe context for an independently assessed agent.

The current RAG candidate set is deliberately smaller than the historical review benchmark because the latter includes synthetic evaluator definitions. Current guidance has not been indexed, retrieval-scored or deployed by this release. The current guide and user evidence guidance are eligible only for separately approved review. The other profiles are not ingestion sources. Production retrieval and assessment-model access are disabled in every manifest.

## Reproduce and verify

Pin a reviewed immutable Git commit, then verify exact paths and hashes in a full clone. The [release manifest](../release/manifest.json) is the package entry point: it records the profile hashes and counts, readiness fingerprint, prior contract compatibility and historical benchmark fingerprints. Digests prove byte consistency, not authenticity; an operator must establish trust and permissions separately. The manifest intentionally does not claim its own containing Git commit (which would be circular). Bind it to the actual immutable commit at distribution time.

From the root:

```sh
python -m pip install -r requirements-dev.txt
python aaet_registry.py --check
python aaet_definition_manifest.py --check
python aaet_requirements.py --check
python aaet_readiness.py --check
python aaet_release.py --check
python aaet.py verify
python -m unittest discover -s tests
```

The dedicated browser workflow must install the pinned Chromium runtime and execute the real browser controls. Missing browser infrastructure is not a pass. The historical RAG and federated workflows reproduce their previous scores, not current guidance retrieval accuracy.

For a deliberate release change, update canonical assets and generate derived metadata where appropriate. Update the package review version and [changelog](../release/CHANGELOG.md); then regenerate readiness and release metadata in this order:

```sh
python aaet_readiness.py --write
python aaet_release.py --write
python aaet_readiness.py --check
python aaet_release.py --check
```

The PR workflow compares with the actual base commit and refuses a changed manifest without a strictly later review version. It also protects the frozen existing-contract and historical-benchmark baselines. The initial release may have no prior release manifest on its base. Do not edit generated digests by hand, bypass a failing check, or silently loosen a prior schema under the same contract version. New incompatible versions require a separately reviewed contract and migration, and old reports must be interpreted with their matching trusted checkout. Existing native formats and eleven read-only operations are unchanged.

## Source freshness and historical benchmarks

The historical local eight-source package and twenty-repository federated lock are evaluator-review generations, not current retrieval. They retain their exact bytes, Git pins, source IDs, locators, questions and recorded floors. The root README intentionally changes; AAET-S008 still names the old README at its historical revision. The new review profile excludes the navigation README and all native evaluator sources. The release check verifies historical ancestry, recorded blob hashes, exact expected README divergence and frozen corpus fingerprints. Additional drift requires review instead of rebuilding the old corpus.

The scheduled workflow checks the current release and runs a read-only comparison of pinned public federated export revisions to current remote default HEADs. Different HEAD is a review signal, not proof of stale source content or incorrect guidance; unavailable remains unavailable. It does not fetch or move the locks, index external material, create a PR, release or deploy. Version a future approved source change explicitly, preserve the old generation, evaluate retrieval and answer support against independently reviewed questions, then consider promotion separately.

## Scope still requiring evaluation

This repository handoff is intended to make the next integration step explicit. A future host must implement independent authentication, scoped capability and record authorisation, resource boundaries, safe excerpt resolution, rate/size limits, isolation, retention, and a separate evaluator environment. Assess the current guidance candidate corpus with representative unseen retrieval and independent evidence-supported answer claims before any production ingestion. Actual commercial models, real services, assistive technology, people and deployment settings need separately authorised evaluation; synthetic and browser calibration do not establish actual accessibility or experience. No manual testing is needed to run this batch of repository checks, and no MCP server, new execution tool, live release or approval has been created.
