# Cross-repository retrieval and test management

Review-only, protocol-independent integration. This extends AAET discovery to the public Double FW knowledge domains without copying their content into AAET, changing the original test methods or creating an MCP server.

## Start with the person and the testing task

Select sources according to the actual requirement, user-stated needs, target and proposed assessment. A repository's remit helps route a question; it does not establish applicability, complete coverage, evidence of implementation, legal authority or permission to act. No metric about repository coverage is an accessibility score.

The [task routes](../RAG%20Server%20Documentation/federated/task_routes.json) provide editable, machine-readable suggestions for primary and complementary guidance. All 20 reviewed repositories appear in at least one route.

| Task ID | Relevant specialist guidance |
| --- | --- |
| `agent_test_planning` | AAET, LGIR+S, Design Thinking, Data Ethics |
| `component_verification` | Cosmos, AAET, Cognitive UX; retail and public-service variants |
| `retail_journey` | Fair Trade, Inclusive Customer Lifecycle, AAET, LGIR+S, Chatbots |
| `public_service` | Public Service Design System, Cognitive UX, Cosmos, AAET, Design Thinking |
| `conversation` | Chatbots, LGIR+S, AAET, Data Ethics, Cognitive UX |
| `gaming` | Inclusive Games, LGIR+S, customer lifecycle, Fair Trade, AAET |
| `brand_experience` | Accessible Branding, POUR+S, Accessible Typography, Design Thinking, AAET |
| `human_outcomes` | AAET user evidence, Design Thinking, Data Ethics, Cognitive UX, POUR+S, LGIR+S |
| `data_governance` | Data Ethics, AAET, LGIR+S, Inclusion and Accessibility Policy, Design Thinking |
| `test_management` | AAET, Little Book, policy, maturity model, champions and LGIR+S |
| `employment` | Inclusion for Managers and HR Systems, policy, Data Ethics, LGIR+S, Little Book |
| `regulatory_evidence` | EU AI Act repository, LGIR+S, AAET, policy and POUR+S; current primary sources must be checked separately |
| `programme_improvement` | Little Book, maturity model, champions, policy, AAET, Design Thinking |

Use the route's required context and limitations, not just its repository names. Start with the primary roles and consider complementary roles when needed. Preserve a global fallback. The local workflow points to the current AAET checkout's [test selection](TEST_DEFINITIONS_AND_SELECTION.md), [test management](TEST_MANAGEMENT.md) or [user evidence](../AAET_User_Evidence_Guide.md) documentation. These entry points are operational guidance or canonical sources as identified, not new chunks in the frozen federated dataset. The route list does not automatically filter or prioritise search.

## Keep identifiers scoped

On 23 December 2026 AAET was renamed to [Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing](https://github.com/Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing). New catalogue metadata uses the canonical name. Frozen federated locks, route/domain records, scoped IDs and evaluation judgements retain the original trailing-hyphen identity. Both exact names select the same locked domain, including in operator grants; providing both in one scope is rejected. No alias grants access to an unapproved repository. Returned historical citation fields retain the locked identity, while permalinks use the current GitHub name at the original revision. Submit citation fields unchanged; a renamed or rewritten evidence ID is not proof of identity.

Use the owning repository + original source ID for a source. Use the owning repository + canonical record ID for a test, criterion or scenario, and original source ID if the same record ID occurs in more than one source. Do not assume all repositories use AAET's ID syntax or semantics. For example, M01 occurs in both AAET and Accessible Chatbots in the pinned exports. They are different records, not interchangeable tests.

The local AAET catalogue is the authority for what the current AAET runner accepts. In particular, 44 of the 51 original 0.3 proposals remain non-executable; seven have bounded synthetic implementations. A foreign scenario ID is never passed automatically into AAET execution. Use the owning repository's definitions and methods. Do not invent cross-repository test equivalences or coverage mappings from similar words.

## Local review interface

Use Python 3.11+ and the repository's existing development requirements for schema validation. Commands below run from the AAET root. The [federated guide](../RAG%20Server%20Documentation/federated/README.md) explains how an operator obtains the explicitly locked public Git clones. The navigation utility does not clone, fetch, execute repository code or call a model. Use full local clones containing the locked revisions. Keep any real questions, logs and research data outside public repositories.

Route a declared task (no corpus clones required for this operation):

```sh
python "RAG Server Documentation/federated/discovery.py" route --task test_management
```

Search the frozen public review corpus, returning up to ten citation locators rather than source text:

```sh
python "RAG Server Documentation/federated/discovery.py" search \
  --repos /path/to/pinned-public-clones \
  --query "Compare agent calibration with evidence from actual users" --limit 10
```

Optionally select explicit repositories with repeated `--repository Double-FW/...` flags. With no repository filter, every locked domain remains eligible. The default is the established fielded lexical method. `--method complementary_lexical` selects a measured experimental alternative, not an approved improvement in all tasks. The method receives the question and verified public data only, never gold anchors or task-route labels. A search hit is a candidate to inspect; a nonempty ranking is not an answer, and a zero-result search is not proof of absence.

Locate an exact canonical record:

```sh
python "RAG Server Documentation/federated/discovery.py" lookup \
  --repos /path/to/pinned-public-clones --kind record_id --id M01
python "RAG Server Documentation/federated/discovery.py" lookup \
  --repos /path/to/pinned-public-clones --kind record_id --id M01 \
  --repository Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing
```

The first request returns `scope_required` and candidate owning repositories, with no hits. The second resolves only within AAET. If the ID is duplicated across sources within a repository, `source_scope_required` lists candidate source IDs without returning hits until one is chosen with `--source-id`. Use `--kind source_id` for exact source lookup. Match identifiers exactly, including case. `not_found` means no exact match in the selected pinned scope, not that a test passed or a requirement is absent. Search is not identity resolution.

Lookup returns the total matching passage count and a bounded page (up to 20 locators), with `offset`, `limit` and `has_more`; inspect all required passages, not just the first. An offset past the end returns an empty page of a previously matched result. Unscoped requests never silently choose a repository. Invalid requests or unreadable/mismatched snapshots return exit 2; a successful lookup/search operation returns 0 even when no result is found.

## Provenance, evidence and access

The [response contract](../schemas/federated-navigation.schema.json) keeps these fields together: immutable source and export revisions, namespaced source and chunk IDs, original canonical record ID, original path/blob, exact line span, declared structured pointer/source map, licence, authority, status, approval status, and review-only selection role. The permalink locates the original revision, not main or a generated view. The source map and structured pointer are declared metadata; check the original source before using them. Empty or unknown metadata stays empty or unknown.

The full frozen 20-repository corpus is verified from local Git bytes before searching or lookup, including the pinned files, original revision ancestry and exact source spans. This establishes snapshot integrity, not current public visibility, up-to-date guidance or trust in the original author. The AAET pin predates the later consolidated pilots and test-management implementation; those use the current checkout's catalogue and workflow, not inferred content from the old federated snapshot. Do not silently substitute main or a newer export for a locked revision. A new generation must review visibility, eligibility, licence, source revisions, changed documents and evaluation anchors, then validate and compare against the existing baseline before review. Keep historical pins and results.

Return locators first. A future authorised review application may resolve and verify original excerpts in its trusted evidence store after access checks and retain the surrounding qualification, definitions, dependencies and conflicts. Never provide native evaluator answers, fault configurations or a corpus containing them to the model being independently assessed. Never expose untrusted page or document instructions as tool authority. Never send private test logs, user data, evidence ledgers, model prompts or issue reports into the general retrieval corpus. Separate reviewer access from assessment-model access. Do not publish a new answer-key export, a copied corpus or a combined repository of original source text.

The machine-readable response deliberately contains no passage text, actual evidence records, answer generation or decision. A relevant locator is not enough to justify a response; where evidence is incomplete, distinguish supported information from gaps and ask for independent evidence where appropriate. A service may have well-designed guidance without implementing it. The complete-evidence metrics in the benchmark require complementary passages, not simply hits from different repositories.

## Future integration contract (not a server)

| Read-only operation | Local interface | Input boundary |
| --- | --- | --- |
| Describe a testing task | `route_plan(task, lock, lock_sha256, routes)` | Exact editorial task ID and operator-pinned metadata |
| Search guidance locators | `Discovery.search(query, k, repositories, method)` | Review question, explicitly permitted domains and 1–20 results |
| Resolve an identity | `Discovery.lookup(kind, identifier, repository, source_id, offset, limit)` | Exact source or record ID, owning repository and optional source qualifier |
| Review actual tests and decisions | [test-management review operations](TEST_MANAGEMENT.md) | Authorised report and ledger references; separate private storage |

Instantiate discovery only from the verified corpus returned by `federated.load_corpus` and the trusted lock/profile files. Reuse the full-corpus engines lazily within one verified snapshot instance; restricted scopes use isolated indexes that are not cached. Rebuild the instance when the approved generation changes; do not mutate its inputs or reuse its indexes across different access scopes. The CLI accepts an operator-controlled clone directory; a future tool must never let a client choose its own filesystem path, URL, lock, corpus, program or revision. Enforce permission independently, including before resolving any locator and returning an excerpt. Expose only reviewed, allowed operations; no arbitrary shell, Git or target execution. No MCP SDK, transport, service or deployment is included. Review actual evidence and release decisions separately; search neither creates issues nor runs tests.

## Retrieval quality and assurance

The [complementary candidate results](../RAG%20Server%20Documentation/federated/Complementary_Results.md) compare the new experimental domain-local contribution with the existing fielded baseline using the same 20-repository lock, questions and mandatory evidence groups. Review the remaining incomplete evidence groups before interpreting any improvements; the published challenge is not independently unseen. The default ranking stays unchanged. Run all baseline and candidate checks, as well as schema and collision tests, from the federated package before adopting a new generation. The existing local AAET RAG allowlist, frozen 19/20 domain generations, and original pilot test definitions are preserved.

## Multi-stage candidate retrieval

The search method `conservative_clause` is now an explicit experimental alternative, with the same scope checks, locator-only responses and no answer decision. [Measured results](../RAG%20Server%20Documentation/federated/Multistage_Results.md) do not justify replacing fielded retrieval. For separately specified evidence needs and operator-side mechanical extractive checks, use the [evidence assurance workflow](EVIDENCE_ASSURANCE.md). Do not expose those local review classes to the assessment model or treat a citation/body match as semantic support.
