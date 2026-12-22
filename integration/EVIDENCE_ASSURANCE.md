# Evidence assurance for authorised review

This is a transport-independent review workflow. It does not assess a person, run an accessibility test, create a finding or expose another MCP operation. See the [measured multi-stage comparison](../RAG%20Server%20Documentation/federated/Multistage_Results.md) and [final readiness boundary](FINAL_READINESS.md).

## Separate the stages of a supported answer

1. Establish the person's goal, scope, stated requirements and intended decision independently of the answer generator. Distinguish service facts, procedure, requirements, human evidence and actual results.
2. Break the task into separately reviewed evidence requirements. A literal query split can help retrieval, but it cannot determine those requirements, resolve ambiguity or authorise anything.
3. Search each evidence requirement within the permitted domains and check the original sources, exact revision and context. Include missing qualifications, definitions, competing evidence and any necessary primary source. Add follow-up searches for unmet needs; do not assume a non-empty result satisfies a need.
4. A separate reviewer declares which original passages actually support each requirement and records the scope of the judgement; unresolved groups stay unresolved. A source may be relevant but not approved, current, applicable or sufficient. Permission to read a source does not prove support. Do not let the generator set its own success criteria or approve its own citations.
5. Draft a response scoped to the supported material and clearly qualify missing, contradictory or unavailable evidence. Distinguish an extractive statement (exact source text) from a paraphrase or synthesis. Verify citations and claim support separately.
6. Retain the independent review and any private answer evidence in the authorised workspace. Export only the permitted metadata. Do not ingest test reports, evaluation assets, answer keys or private assessment data into general guidance.

## Candidate planning

The default review session remains fielded lexical. The existing `search_guidance` operation and `discovery.py search` also accept `conservative_clause` as a measured experimental method (not a change of default). It retains the full question and adds bounded clause/domain retrieval with soft diversity. No answer decision is returned.

Trusted local review code in `RAG Server Documentation/federated/evidence_assurance.py` additionally provides `CandidatePlanner(verified_chunks, profiles, permitted_repositories, method)`. A trusted operator supplies the already verified pinned corpus, exact granted repository scope and reviewed experimental method. Use `plan({requirement_id: subquestion}, limit=5)` for up to 16 independently defined requirements and up to 10 candidates per requirement. Results contain exact identity locators, counts and unreviewed/no-lexical-match status, not source text, requirements text or claims. A no-match outcome is a reason to investigate, not proof of absence; even all queries returning candidates leaves sufficiency unassessed. Resolve any locator through separately authorised access.

## Extractive draft control

`ExtractiveReview(verified_chunks, permitted_repositories, approved_groups)` is an offline operator-side check. The operator supplies an independently reviewed, explicit mapping of requirement IDs to approved chunk IDs, using only the scoped verified corpus; a group can have no approved passage yet. These are private local review inputs, not new answer keys or model-supplied fields. Use the loaded original-source records, never trust raw chunk data or an approval mapping provided by an answer generator.

The review method accepts a deliberately limited structured draft with only:

- `decision`: complete, partial, clarify or unavailable.
- `claims`: up to 32 rows, each with a requirement ID, exact source locator (chunk/repository/source/revision/blob/start/end), and exact full passage text (bounded at 64 KiB). The text is only used locally in memory and is not echoed or persisted by the checker.

There is no free-text answer field or generative tool. Each claim must refer to a separately approved passage and preserve exact identity and the complete passage, including its qualifiers. Missing groups, duplicate claims, extra/unapproved or out-of-scope citations, altered quotes and a claim of completeness with missing groups are rejected as inconsistent. A partial response must match some but not all groups; a clarification can be appropriate even if potentially relevant material exists. An unavailable draft with known approved evidence is inconsistent; an unresolved group does NOT establish that evidence does not exist.

The result is metadata only: counts of valid and invalid claims, missing approved requirement IDs, and decision consistency. It always says semantic support and actual answerability are not assessed, and produces no release decision. Even exact complete quotes can be misleading out of context; independently review source authority, applicability, contradictions, framing, necessary qualifications and actual user outcomes. This control cannot verify paraphrase accuracy, entailment, correctness of the operator's approved groups, or whether the requirements themselves are complete.

These two local classes are not added as remote tools; the existing operation inventory stays unchanged. Do not expose them, the review corpus, or the evaluator to a model undergoing independent assessment. No authentication, access-grant service, network, arbitrary path or MCP transport is implemented.

## Validate

The federated CI runs synthetic positive/negative controls, a scoped exercise against the verified public snapshots, and the locked aggregate retrieval benchmark. The controlled examples are not a new unseen human-judged answer dataset. For future independent answer evaluation, freeze disjoint question families and expected evidence/qualifications before tuning, obtain independent judgement of alternative evidence and generated answer claims, and keep private annotations separate from the retrieval index and assessment model. Use real host and user evidence as needed; absent evidence is never a pass.
