# Sync AAET guidance to Hugging Face

One-way publication from [AAET on GitHub](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing) to [the Hugging Face dataset](https://huggingface.co/datasets/GarethFW/AAET_Agent_assisted_Accessibility_and_Experience_Testing). The current review profile permits only `AAET_User_Evidence_Guide.md` (AAET-S001) and `guidance/Testing_and_Evidence.md` (AAET-G001). This dataset is guidance for authorised review. It is not a distribution of the executable test suite, current test definitions or historical retrieval benchmarks.

Default/production retrieval remains disabled. Do not give the dataset or evaluator material to an agent undergoing assessment. Generated figures/scenarios remain illustrative, not new participant findings.

## 1. Create the token

Open [Hugging Face access tokens](https://huggingface.co/settings/tokens). Create a **fine-grained** token named `aaet-github-sync`, select `GarethFW/AAET_Agent_assisted_Accessibility_and_Experience_Testing`, and allow **read and write repository-content access**. Create and copy it.

**Expected:** a dataset-scoped token. Never put it in chat, files, issues or commits.

## 2. Add the secret and variable

At [GitHub Actions secrets](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/settings/secrets/actions), add `HF_TOKEN` with the copied token.

At [GitHub Actions variables](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/settings/variables/actions), add `HF_DATASET_ID` with exactly `GarethFW/AAET_Agent_assisted_Accessibility_and_Experience_Testing`.

**Expected:** both names are listed; the secret value remains hidden.

## 3. Review and merge the sync pull request

Open [pull requests](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/pulls) and review the Hugging Face sync PR. It includes:

| File | Purpose |
| --- | --- |
| [scripts/sync_huggingface.py](../scripts/sync_huggingface.py) | Verifies committed release/profile/source bytes and builds and publishes the fixed dataset. |
| [huggingface/export-config.json](export-config.json) | Fixed destination, review mode and two-source allowlist. |
| [huggingface/requirements.txt](requirements.txt) | Publishing and validation dependencies. |
| [huggingface/tests/test_sync_huggingface.py](tests/test_sync_huggingface.py) | Source-boundary and publisher regression tests. Kept outside the native evaluator's test directory. |
| [huggingface/SETUP.md](SETUP.md) | These instructions. |
| [.github/workflows/huggingface-sync.yml](../.github/workflows/huggingface-sync.yml) | Manual and weekly one-way publication. |

The PR also increments the review package and refreshes generated readiness/release fingerprints. The unchanged starting commit had a stale README digest; the baseline release check failed before any sync changes. The PR retains frozen historical/compatibility baselines, source memberships, original tests and permission flags.

**Expected:** the sync files and consistent release metadata are on main. Merging alone does not publish.

## 4. Run the first sync

Open [the workflow](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing/actions/workflows/huggingface-sync.yml). Select **Run workflow → main → Run workflow**. Open the run to inspect package checks, publisher tests, build and publication.

**Expected:** all steps turn green; the build log identifies the source commit and document/section counts.

## 5. Check Hugging Face

Open [Files and versions](https://huggingface.co/datasets/GarethFW/AAET_Agent_assisted_Accessibility_and_Experience_Testing/tree/main). Check `README.md`, `LICENSE`, `documents.jsonl`, `knowledge_chunks.jsonl`, `provenance.json`, `record_schema.json` and `export_manifest.json`.

Compare `source_commit` in provenance with the build log. It also records the package version, source-profile hash and release-manifest hash. The dataset configurations are `review_documents` and `review_sections`, both with a `review` split. They overlap; do not count them as independent evidence.

**Expected:** two complete guidance documents and their heading-based sections, retaining exact text, IDs, status, qualifications and line ranges. Viewer processing may take time and requires first-run verification.

## Weekly operation and troubleshooting

Runs are scheduled for Mondays at **07:23 UTC**, 07:23 GMT or 08:23 BST; GitHub may delay them. Edit canonical guidance in GitHub and maintain release fingerprints through the existing reviewed release process. Source eligibility changes require separate review of the export allowlist. No external pages are fetched. Private records, native answers, fixtures, reports, prompts, test-manager assets and frozen benchmarks remain excluded.

The publisher refuses a changed target, changed eligibility, stale source fingerprints, an unrecognised destination card/provenance and concurrent destination changes. It preserves unrelated files and visibility and makes no commit for an unchanged export.

- **401/403:** review the token's selected dataset and write permissions, then replace `HF_TOKEN` if needed.
- **Package/source check failure:** review the original change and regenerate versioned metadata through AAET's existing process; do not bypass it.
- **Destination card/provenance needs review:** inspect its contents and history before replacing anything.
- **Workflow missing:** confirm the PR is merged to main and Actions is enabled.

A green publication verifies a transfer, not service accessibility, real user outcomes, a model evaluation, production approval or an MCP deployment. Downloads, external indexes and models do not update automatically.
