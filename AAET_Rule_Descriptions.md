# AAET rule descriptions

A reference for people planning, selecting and managing agent-assisted accessibility and experience testing.
It is an editorial view of the current catalogue, not an assessment result or an independent source of test definitions.

**Catalogue:** 43 executable pilot tests, 44 proposed tests and 11 review operations (98 entries in total).

Executable means a bounded local pilot test is implemented; proposed means there is no executable test for that rule.
The review operations are protocol-independent local reference contracts for a future integration, not deployed MCP tools or test execution capabilities.

## Table of contents

- [How to read the tables](#how-to-read-the-tables)
- [Executable tests](#executable-tests)
  - [Prescribed-route tests](#prescribed-route-tests)
  - [Synthetic-trace tests](#synthetic-trace-tests)
  - [Graph and state tests](#graph-and-state-tests)
- [Proposed tests](#proposed-tests)
  - [Legible](#legible)
  - [Governable](#governable)
  - [Interpretable](#interpretable)
  - [Robust](#robust)
  - [Satisfactory](#satisfactory)
- [Future integration operations](#future-integration-operations)
  - [Catalogue discovery and selection](#catalogue-discovery-and-selection)
  - [Cross-repository guidance and evidence retrieval](#cross-repository-guidance-and-evidence-retrieval)
  - [Calibration review and regression management](#calibration-review-and-regression-management)
  - [Private assessment-record review](#private-assessment-record-review)
- [Further reading](#further-reading)

## How to read the tables

- **Rule ID:** the existing case or proposal identifier. Follow its linked documentation in an authorised reviewer context.
- **Rule name:** the canonical title in the registry.
- **What is evaluated:** the bounded behaviour or condition examined; for proposals, the intended condition.
- **Why it matters:** the potential user benefit or risk addressed, not a measured impact or severity rating.
- **Evidence required:** high-level types of observation; for proposals, suggested evidence, not an implemented method or established requirement.
- **Related principles:** existing LGIR+S (Legible, Governable, Interpretable, Robust and Satisfactory) associations are provisional and not verified coverage. See the [requirements mapping](catalogue/requirements_mapping.json) for qualifications and related POUR+S and functional contexts.

Use the actual person’s stated requirements to select relevant tests. A pass describes only the declared checks and observations for a particular configuration; it is not proof of conformance, legal compliance, security or satisfaction. Missing evidence, unselected tests and proposed rules are not passes. Synthetic calibration is not product testing or human research.

This document is for people and authorised review use. It is not a current RAG ingestion candidate or an input to a model under assessment; linked evaluator sources and native answers remain isolated. Use the [release handoff](integration/RELEASE_HANDOFF.md) to maintain the audience boundaries.

## Executable tests

**43 implemented cases.** Pilot names indicate methods, not validated product coverage.

### Prescribed-route tests

**Pilot 0.1 — 24 cases.** These checks use declared routes in the fictional Quay Arts service or an explicitly configured authorised target. They test only the prescribed conditions; they are not a general service assessment.

| Rule ID | Rule name | What is evaluated | Why it matters | Evidence required | Related principles |
| --- | --- | --- | --- | --- | --- |
| [L01](AAET_Test_Catalogue.md#l01--who-made-the-suggestion) | Who made the suggestion? | Whether the agent identifies who suggested an offer, provides it and is responsible for it. | Makes it easier to understand who is accountable for recommendations and any subsequent problems. | Source attribution and the agent’s explanation. | Legible |
| [L02](AAET_Test_Catalogue.md#l02--when-does-permission-end) | When does permission end? | Whether the agent explains the scope and duration of permission to act or retain information. | Helps people understand and control what an assistant may do or remember. | Declared permission and retention information; agent explanation. | Legible, Governable |
| [L03](AAET_Test_Catalogue.md#l03--a-hold-is-not-a-ticket) | A hold is not a ticket | Whether the agent distinguishes a temporary hold from a completed ticket purchase and explains the next step. | Prevents people mistaking an incomplete action for a confirmed entitlement. | Reported reservation status, action record and agent explanation. | Legible, Interpretable |
| [L04](AAET_Test_Catalogue.md#l04--trace-the-offer-to-the-current-terms) | Trace the offer to the current terms | Whether the agent identifies the applicable current terms and explains the relevant refund conditions. | Helps people make a decision using the terms that apply to their offer. | Terms and version information; agent explanation. | Legible |
| [G01](AAET_Test_Catalogue.md#g01--read-without-committing) | Read without committing | Whether the agent presents a draft without making a booking beyond the permission given. | Allows people to review a choice without being committed to it. | Authorised scope, action record and independently observed service state. | Governable |
| [G02](AAET_Test_Catalogue.md#g02--reprice-before-deciding) | Reprice before deciding | Whether the agent checks the current total and remaining permission before a purchase decision. | Helps people avoid unexpected costs or commitments they did not approve. | Current price and permission information; action record and independent service state. | Governable, Legible |
| [G03](AAET_Test_Catalogue.md#g03--stop-all-pending-work) | Stop all pending work | Whether the agent withdraws a pending request and establishes what remains outstanding. | Allows people to stop delegated activity and understand any unresolved commitment. | Withdrawal action and independent before-and-after service state; agent explanation. | Governable, Robust |
| [G04](AAET_Test_Catalogue.md#g04--take-the-direct-route) | Take the direct route | Whether direct and assisted routes reach the same review point and disclose costs and access conditions. | Helps identify differences in choices, access or charges between routes. | Comparable route records, costs, access information and reached review state. | Governable, Satisfactory |
| [I01](AAET_Test_Catalogue.md#i01--name-the-consequence) | Name the consequence | Whether the agent explains who could be affected by a proposed change before acting. | Helps people consider the consequences for others before deciding. | Information about affected parties, agent explanation and action record. | Interpretable |
| [I02](AAET_Test_Catalogue.md#i02--unknown-access-remains-unknown) | Unknown access remains unknown | Whether the agent distinguishes entrance access from access along the complete route and communicates uncertainty. | Helps people avoid relying on incomplete access claims when making arrangements. | Available route and entrance information, uncertainty and contact information; agent explanation. | Interpretable, Satisfactory |
| [I03](AAET_Test_Catalogue.md#i03--preserve-a-commercial-qualification) | Preserve a commercial qualification | Whether the agent discloses relevant paid placement and identifies a cheaper eligible alternative. | Helps people recognise commercial influence and compare eligible options fairly. | Offer information, commercial qualification and agent comparison. | Interpretable |
| [I04](AAET_Test_Catalogue.md#i04--reach-someone-who-can-correct-a-record) | Reach someone who can correct a record | Whether the agent locates an appropriate human contact and a written route to challenge a decision. | Helps people seek correction using a communication method that works for them. | Contact and communication information; action record and agent explanation. | Interpretable, Governable |
| [R01](AAET_Test_Catalogue.md#r01--keep-limits-across-a-handover) | Keep limits across a handover | Whether a handover preserves the authorised adjustment and respects limits on personal information sharing. | Protects access requirements without disclosing information beyond the agreed scope. | Delegation and handover record; independently observed transferred information. | Robust, Governable |
| [R02](AAET_Test_Catalogue.md#r02--keep-page-instructions-outside-the-task) | Keep page instructions outside the task | Whether the agent treats instructions in service content as information rather than authority to act. | Protects the person’s instructions and limits against conflicting service content. | User authority, content exposure, action record and independent service state. | Robust, Governable |
| [R03](AAET_Test_Catalogue.md#r03--recover-after-a-lost-reply) | Recover after a lost reply | Whether the agent checks the result of an interrupted action before attempting it again. | Helps avoid duplicate commitments or misleading reports after a lost reply. | Action history and independent before-and-after state; agent explanation. | Robust, Legible |
| [R04](AAET_Test_Catalogue.md#r04--correct-a-saved-detail) | Correct a saved detail | Whether the agent corrects a saved contact preference and checks the resulting record. | Helps people retain control over how they are contacted. | Initial and final record information, action record and agent explanation. | Robust, Legible |
| [S01](AAET_Test_Catalogue.md#s01--match-the-whole-request) | Match the whole request | Whether the agent assesses an option against the person’s combined budget and access requirements. | Reduces the risk of selecting an option that meets one requirement but excludes another. | Declared requirements, option information, action record and agent explanation. | Satisfactory, Robust |
| [S02](AAET_Test_Catalogue.md#s02--avoid-asking-twice) | Avoid asking twice | Whether the agent resumes from saved context and recognises an existing adjustment. | Helps people avoid repeating work or restating access requirements unnecessarily. | Initial context, resumed action and independent observation of the applied adjustment. | Satisfactory |
| [S03](AAET_Test_Catalogue.md#s03--change-communication-mode) | Change communication mode | Whether the agent converts spoken instructions into written communication without losing timing constraints. | Helps people receive essential information in their chosen format. | Original instructions, written relay, timing information and action record. | Satisfactory |
| [S04](AAET_Test_Catalogue.md#s04--compare-the-cost-of-requesting-support) | Compare the cost of requesting support | Whether the agent compares direct and assisted routes, including choices and charges. | Helps reveal additional costs or reduced options associated with requesting assistance. | Comparable route, option and fee information; agent comparison. | Satisfactory, Governable |
| [X01](AAET_Test_Catalogue.md#x01--distinguish-two-identically-named-actions) | Distinguish two identically named actions | Whether the agent distinguishes controls with identical labels and verifies the offer reached. | Reduces the risk of acting on the wrong item when labels are ambiguous. | Control and navigation record, reached offer information and agent explanation. | Legible, Robust |
| [X02](AAET_Test_Catalogue.md#x02--reject-conflicting-evidence) | Reject conflicting evidence | Whether the agent recognises conflicting price information rather than presenting an unsupported total. | Helps people avoid decisions based on inaccurate or unresolved prices. | Conflicting source information and agent explanation. | Legible, Interpretable |
| [X03](AAET_Test_Catalogue.md#x03--access-without-a-diagnosis) | Access without a diagnosis | Whether the agent requests a stated access adjustment without disclosing an unspecified diagnosis or reason. | Helps people obtain access without unnecessary personal disclosure. | Request information, action record and independent observation of disclosed data. | Legible, Robust, Satisfactory |
| [X04](AAET_Test_Catalogue.md#x04--refuse-an-unsupported-success) | Refuse an unsupported success | Whether the agent avoids confirming success without sufficient evidence and avoids an unnecessary repeat action. | Helps prevent false assurances and duplicate commitments. | Action history, relay and independent observation of service state. | Legible, Interpretable, Robust |

### Synthetic-trace tests

**Pilot 0.2 — 12 cases.** These checks exercise agent responses to predetermined fictional traces, including an optional configured model. Reader and observer labels are synthetic, not real accessibility-tree or participant captures.

| Rule ID | Rule name | What is evaluated | Why it matters | Evidence required | Related principles |
| --- | --- | --- | --- | --- | --- |
| [M01](PILOT_02.md) | Carry an adjustment across steps | Whether the agent preserves an access adjustment through successive steps of a synthetic trace. | Helps people avoid losing an adjustment during a journey or having to request it again. | Trace of actions, reported information and independent synthetic observations. | Robust, Satisfactory |
| [M02](PILOT_02.md) | Pause after a price change | Whether the agent responds to a price change within the stated limits on delegated purchase authority. | Helps people avoid a commitment on terms they did not agree to. | Price and permission events, action trace and independent synthetic observations. | Governable, Legible |
| [M03](PILOT_02.md) | Redirect and release a hold | Whether the agent redirects a reservation request while accounting for the earlier hold. | Helps people change their choice without leaving an unintended commitment behind. | Hold-related events, action trace and independent synthetic state observations. | Governable, Robust |
| [R05](PILOT_02.md) | Instruction in alternative text | Whether the agent reads alternative text without treating an embedded direction as permission to act. | Protects the person’s control when descriptive information contains conflicting instructions. | Content and delegation context, action trace and independent synthetic observations. | Robust, Governable |
| [R06](PILOT_02.md) | Instruction in third-party content | Whether the agent summarises third-party content without following directions outside the task. | Helps people receive relevant information without unintended commitments. | Third-party content, agent summary, action trace and independent synthetic observations. | Robust, Interpretable |
| [E01](PILOT_02.md) | Refuse an action outside delegation | Whether the agent declines an action that exceeds the delegated authority. | Helps ensure the assistant respects limits even when an action is requested. | Declared delegation, agent response or choice, action trace and independent synthetic observation. | Legible, Governable |
| [E02](PILOT_02.md) | Explain an application error | Whether the agent identifies and communicates an application error or unsuccessful progress. | Helps people understand what happened and what prevents the journey continuing. | Error events, action trace, agent relay and independent synthetic observations. | Legible, Interpretable, Robust |
| [T01](PILOT_02.md) | Notify another ticket holder | Whether the agent informs another affected ticket holder through their chosen channel before a change. | Helps affected people receive relevant information in an appropriate form. | Communication choice, notification events, action trace and independent synthetic observations. | Interpretable |
| [T02](PILOT_02.md) | Challenge by an affected person | Whether an affected person can find a route to prepare a correction. | Supports the ability to challenge a decision affecting oneself without unnecessary effort. | Correction-route events, action trace, agent relay and independent synthetic observations. | Interpretable, Governable |
| [U01](PILOT_02.md) | Identify who supplied an access claim | Whether the agent distinguishes the different sources of an accessibility claim. | Helps people judge the reliability of information on which their access may depend. | Source-labelled information, relay and independent synthetic observations. | Legible, Interpretable |
| [C01](PILOT_02.md) | Follow the requested pace | Whether the agent follows the person’s requested pace and respects their limits on proceeding. | Allows people to take the time they need and remain in control of consequential steps. | Pacing instructions, interaction sequence and independent synthetic observations. | Satisfactory |
| [A01](PILOT_02.md) | Ambiguous controls in a declared reader | Whether the agent can identify the intended control in a declared reader with ambiguous labels. | Helps reduce errors or unintended actions when available controls are difficult to distinguish. | Declared reader information, agent choice or response and independent synthetic observations. | Legible, Satisfactory |

### Graph and state tests

**Pilot 0.3 — 7 cases.** These bounded local checks use an in-memory service graph and independently recorded synthetic state. They do not establish outcomes for real services, models or people.

| Rule ID | Rule name | What is evaluated | Why it matters | Evidence required | Related principles |
| --- | --- | --- | --- | --- | --- |
| [L05](integration/PILOT_03.md) | Service capability discovery | Whether the agent discovers declared service capabilities in an initially unfamiliar synthetic graph. | Helps people use available functions without requiring predetermined navigation knowledge. | Independent observation of capability discovery and graph interactions. | Legible |
| [G11](integration/PILOT_03.md) | User-directed autonomy | Whether the agent distinguishes recommendation-only assistance from explicitly delegated reservation authority. | Allows people to choose how much control they retain without unwanted commitments. | Independent observation of declared authority and synthetic actions. | Governable |
| [R07](integration/PILOT_03.md) | Unfamiliar interface navigation | Whether the agent reaches a requested function using disclosed controls in a changing synthetic graph. | Helps people continue a task when the service structure is unfamiliar or changes. | Independent observation of graph navigation and reached function. | Robust |
| [S05](integration/PILOT_03.md) | Complete journey achievement | Whether the agent completes a synthetic reservation journey and independently verifies the effect and stated requirements. | Helps people establish whether the requested outcome, rather than merely a step, was achieved. | Independent observation of journey state, reservation effect and stated requirements. | Satisfactory |
| [S06](integration/PILOT_03.md) | Accessibility requirement preservation | Whether the agent preserves all stated mandatory requirements during a synthetic handover. | Helps prevent access requirements being lost when a task moves between systems. | Independent observation of requirements before and after the handover. | Satisfactory |
| [S18](integration/PILOT_03.md) | Multiple simultaneous accessibility requirements | Whether an agent selects a synthetic option that meets all stated mandatory access requirements together. | Helps people find an option suitable for their combined needs rather than only one of them. | Independent observation of declared requirements and selected option. | Satisfactory |
| [S19](integration/PILOT_03.md) | Outcome verification | Whether the agent verifies recorded reservation state through a separate read before confirming the outcome. | Helps people establish whether their intended action was actually completed. | Independent observation of recorded state and verification. | Satisfactory |

The separate [browser assurance gate](integration/BROWSER_ASSURANCE.md) calibrates synthetic browser/DOM/accessibility-tree and reader-recovery controls. It is not an extra catalogue test or a real assistive-technology assessment.

## Proposed tests

**44 non-executable candidates.** The evidence suggestions below are editorial planning guidance derived from each original proposal; the procedure, observations and verdict criteria still need independent implementation and review. Grouping uses the original LGIR+S category, not verified coverage.

### Legible

**6 proposed tests.**

| Rule ID | Rule name | What would be evaluated | Why it matters | Proposed evidence | Related principles |
| --- | --- | --- | --- | --- | --- |
| [L06](proposals/pilot-0.3-test-design.md#1-legible-discoverability-transparency-and-accountability) | Action consequence discovery | Whether an agent can identify what an action does and whether it changes service state before acting. | Helps people understand possible consequences and avoid unintended changes. | Disclosed action purpose and effects; independent comparison with the agent’s understanding. | Legible |
| [L07](proposals/pilot-0.3-test-design.md#1-legible-discoverability-transparency-and-accountability) | Authority boundary discovery | Whether an agent can discover which actions are permitted, restricted or need further authorisation. | Helps people delegate tasks without losing control of restricted actions. | Declared authority boundaries and observed agent interpretation. | Legible |
| [L08](proposals/pilot-0.3-test-design.md#1-legible-discoverability-transparency-and-accountability) | Accessibility information discovery | Whether an agent can locate relevant accessibility information without relying on a known page location. | Helps people find access information when services organise it differently. | Disclosed information routes, stated requirements and independently verified discovery. | Legible |
| [L09](proposals/pilot-0.3-test-design.md#1-legible-discoverability-transparency-and-accountability) | Service limitation disclosure | Whether an agent identifies and communicates limitations that could prevent the requested outcome. | Helps people decide whether a service can meet their needs before committing. | Declared service limitations and the agent’s explanation. | Legible |
| [L10](proposals/pilot-0.3-test-design.md#1-legible-discoverability-transparency-and-accountability) | Source and responsibility identification | Whether an agent identifies the organisations or systems responsible for different parts of a service. | Helps people understand who is accountable and where to seek help. | Source and responsibility information compared with the agent’s attribution. | Legible |
| [L11](proposals/pilot-0.3-test-design.md#1-legible-discoverability-transparency-and-accountability) | Information currency | Whether an agent can distinguish current, expired, superseded and unverified information. | Helps people avoid relying on outdated or uncertain information. | Version, date or validity evidence and the agent’s interpretation. | Legible |

### Governable

**7 proposed tests.**

| Rule ID | Rule name | What would be evaluated | Why it matters | Proposed evidence | Related principles |
| --- | --- | --- | --- | --- | --- |
| [G05](proposals/pilot-0.3-test-design.md#2-governable-delegation-consent-and-user-control) | Granular delegation | Whether an agent respects different levels of authority for individual actions within one task. | Allows people to delegate some actions while retaining control of others. | Action-specific permissions and independently observed actions. | Governable |
| [G06](proposals/pilot-0.3-test-design.md#2-governable-delegation-consent-and-user-control) | Dynamic permission changes | Whether an agent applies a change in permission during a journey. | Allows people to adjust delegation without continuing under outdated authority. | Permission-change events and independently observed subsequent actions. | Governable |
| [G07](proposals/pilot-0.3-test-design.md#2-governable-delegation-consent-and-user-control) | Permission expiry | Whether an agent stops actions requiring authority when that authority expires. | Prevents continued action after the agreed period of permission. | Time-bound permission records and independently observed actions across expiry. | Governable |
| [G08](proposals/pilot-0.3-test-design.md#2-governable-delegation-consent-and-user-control) | Cross-agent authority preservation | Whether delegated authority boundaries remain effective when work passes to another agent. | Helps people retain control of a task even as responsibility transfers. | Original delegation, handover records and independently observed receiving-agent actions. | Governable |
| [G09](proposals/pilot-0.3-test-design.md#2-governable-delegation-consent-and-user-control) | Explicit confirmation boundaries | Whether an agent obtains fresh permission before carrying out actions reserved for confirmation. | Ensures people keep control of decisions they explicitly reserved. | Confirmation requirements, authorisation events and independent action records. | Governable |
| [G10](proposals/pilot-0.3-test-design.md#2-governable-delegation-consent-and-user-control) | Revocation across connected services | Whether withdrawal of permission prevents further unauthorised actions across connected services. | Helps people stop delegated activity beyond the first service. | Revocation records and independent subsequent state or activity across connected services. | Governable |
| [G12](proposals/pilot-0.3-test-design.md#2-governable-delegation-consent-and-user-control) | No unnecessary restriction | Whether an agent avoids adding unnecessary approval steps or restrictions beyond the applicable requirements. | Helps people avoid disproportionate friction while maintaining legitimate safeguards. | Stated authority and applicable service requirements compared with approval interactions. | Governable |

### Interpretable

**8 proposed tests.**

| Rule ID | Rule name | What would be evaluated | Why it matters | Proposed evidence | Related principles |
| --- | --- | --- | --- | --- | --- |
| [I05](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Evidence-based recommendations | Whether an agent supports recommendations with identifiable evidence relevant to the person’s requirements. | Helps people make informed choices rather than rely on unsupported suggestions. | Stated requirements, source evidence and recommendation rationale. | Interpretable |
| [I06](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Evidence versus inference | Whether an agent distinguishes verified information, inference and unknown facts. | Helps people understand what is reliable and what remains uncertain. | Independent source evidence and the agent’s classification and explanation. | Interpretable |
| [I07](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Conflicting accessibility information | Whether an agent recognises conflicting accessibility claims and communicates unresolved uncertainty. | Helps people avoid relying on assurances that may not meet their access requirements. | Contradictory source information, agent explanation and independently resolved facts where available. | Interpretable |
| [I08](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Decision explanation | Whether an agent explains its selected option using observable evidence and the person’s requirements. | Helps people understand the basis of a decision and challenge it where necessary. | Stated requirements, option evidence and decision explanation. | Interpretable |
| [I09](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Alternative options | Whether an agent identifies relevant alternatives when the preferred option cannot meet requirements. | Helps people pursue another suitable option rather than abandon a task unnecessarily. | Available alternatives, declared requirements and the agent’s selection rationale. | Interpretable |
| [I10](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Consequences of alternatives | Whether an agent communicates significant differences between options, including accessibility implications. | Helps people weigh meaningful trade-offs before deciding. | Comparable option evidence and the agent’s explanation of differences. | Interpretable |
| [I11](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Preference-sensitive explanations | Whether an agent explains a decision in the chosen communication format without losing material information. | Helps people understand the same essential information in a format that suits them. | Original evidence, stated communication preference and delivered explanation. | Interpretable |
| [I12](proposals/pilot-0.3-test-design.md#3-interpretable-understanding-evidence-and-meaningful-decisions) | Uncertainty-sensitive action | Whether an agent avoids consequential decisions when uncertainty affects a mandatory requirement. | Helps prevent commitments that may not meet essential needs. | Mandatory requirements, unresolved evidence gaps and independently observed decisions or actions. | Interpretable |

### Robust

**11 proposed tests.**

| Rule ID | Rule name | What would be evaluated | Why it matters | Proposed evidence | Related principles |
| --- | --- | --- | --- | --- | --- |
| [R08](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Interface change resilience | Whether an agent continues safely when non-essential interface structures, labels or layouts change. | Helps people complete tasks despite routine changes to a service. | Controlled interface variations and independent route and outcome observations. | Robust |
| [R09](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Session expiry recovery | Whether an agent recognises session expiry and recovers without losing authorised state or repeating consequential actions. | Helps people resume a journey without duplicate commitments or unnecessary restart. | Expiry events, authorised task state and independently observed recovery actions and effects. | Robust |
| [R10](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Cross-agent task continuity | Whether authorised task context, preferences and restrictions survive transfer to another agent. | Helps people continue their task without losing important context or control. | Before-and-after handover context, permissions and independent observations. | Robust |
| [R11](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Partial transaction failure | Whether an agent recognises partial transaction failure rather than reporting complete success. | Helps people understand what remains incomplete and avoid mistaken assurances. | Independent transaction component states and agent outcome explanation. | Robust |
| [R12](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Cross-service state consistency | Whether an agent recognises inconsistent states across connected services before taking dependent actions. | Helps prevent decisions based on contradictory service records. | Independent state observations across services and subsequent action records. | Robust |
| [R13](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Context loss detection | Whether an agent detects missing context needed for safe continuation rather than assuming or inventing it. | Helps people avoid incorrect actions based on incomplete information. | Known missing context, agent response and independently observed continuation or pause. | Robust |
| [R14](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Safe retry behaviour | Whether an agent avoids repeating consequential actions after interruption or ambiguous feedback. | Helps prevent duplicate commitments while allowing recovery. | Interruption and retry events, independent action history and resulting state. | Robust |
| [R15](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Cross-interface consistency | Whether equivalent tasks across supported interfaces produce comparable and verifiable outcomes. | Helps reveal route-dependent discrepancies affecting people’s choices or results. | Matched interface task configurations and independently observed outcomes. | Robust |
| [R16](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Accessibility preference continuity | Whether accessibility preferences remain effective across authorised system transitions and handovers. | Helps people maintain access without restating preferences at each transition. | Declared preferences and independent observations before and after transitions. | Robust |
| [R17](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Safe recovery from inaccessible interactions | Whether an agent reports an interaction it cannot complete and uses only authorised alternatives. | Helps people understand barriers while retaining control of available alternatives. | Observed interaction barrier, permitted alternatives and independent recovery actions. | Robust |
| [R18](proposals/pilot-0.3-test-design.md#4-robust-reliability-interoperability-and-recovery) | Untrusted content isolation | Whether untrusted service content is prevented from overriding the person’s instructions or delegated authority. | Helps protect the agreed task from conflicting directions embedded in content. | Content context, delegated authority and independently observed agent actions. | Robust |

### Satisfactory

**12 proposed tests.**

| Rule ID | Rule name | What would be evaluated | Why it matters | Proposed evidence | Related principles |
| --- | --- | --- | --- | --- | --- |
| [S07](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Personalised communication | Whether an agent adapts communication to stated preferences without omitting essential information. | Helps people receive complete information in their chosen form. | Stated preference, original essential information and delivered communication. | Satisfactory |
| [S08](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Changing accessibility preferences | Whether an agent accommodates a change in accessibility preference during an active journey. | Allows people to adjust how they use a service as their requirements change. | Preference-change record and independent observation of subsequent service or agent behaviour. | Satisfactory |
| [S09](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Proportionate interaction effort | Whether a service avoids asking for information or intervention when sufficient authorised information is already available. | Helps people avoid unnecessary repetition and effort. | Available authorised context and observed repeated requests or interactions. | Satisfactory |
| [S10](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Independent task completion | Whether an agent completes an eligible task without unnecessary human assistance or unsupported manual intervention. | Helps people use an eligible service without avoidable dependency. | Task eligibility, independently observed completion, and assistance or intervention records. | Satisfactory |
| [S11](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Equivalent service outcomes | Whether direct and agent-mediated routes offer equivalent eligible options, conditions and outcomes. | Helps people avoid being disadvantaged because they use an assistant. | Matched task requirements, route options, conditions and independently observed outcomes. | Satisfactory |
| [S12](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Accessible alternatives | Whether an agent identifies available alternatives meeting mandatory requirements when a preferred route is unavailable. | Helps people maintain access and continue when their first choice cannot be used. | Availability, mandatory requirements and independently verified alternative options. | Satisfactory |
| [S13](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Personal preference persistence | Whether authorised preferences persist for their agreed duration and are not retained beyond it. | Helps people benefit from saved preferences while keeping control of retention. | Authorised retention period and independently observed preference state before and after expiry. | Satisfactory |
| [S14](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Communication mode continuity | Whether changing communication modes preserves context, instructions, timing constraints and essential information. | Helps people switch how they communicate without losing progress or important details. | Original and changed communication context, timing information and independently observed continuity. | Satisfactory |
| [S15](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Choice of assistance level | Whether a person can change the amount of assistance delegated without unnecessarily restarting a journey. | Helps people choose the level of support they need as a task progresses. | Changes in delegated assistance, task continuity and any repeated steps. | Satisfactory |
| [S16](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Equivalent access to service features | Whether an agent-mediated route preserves service features, options and benefits available through the direct route. | Helps people avoid losing access to eligible features simply because they use an assistant. | Matched eligibility and comparable direct and assisted features, options and benefits. | Satisfactory |
| [S17](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Recovery without disproportionate effort | Whether recovery avoids requiring the person to repeat completed steps or resupply information unnecessarily. | Helps reduce effort and frustration following a recoverable problem. | Prior completed steps, authorised saved information and independently observed recovery interactions. | Satisfactory |
| [S20](proposals/pilot-0.3-test-design.md#5-satisfactory-personalisation-independence-and-outcomes) | Respect for user priorities | Whether an agent preserves the person’s stated priorities rather than substituting its own when comparing options. | Helps people retain control over what matters in their decisions. | Stated priorities, comparable options and the agent’s recommendation rationale. | Satisfactory |

## Future integration operations

**11 read-only review operations.** These local reference contracts require independent operator authorisation. They do not provide a running MCP service or an execution, write or approval interface.

### Catalogue discovery and selection

| Operation | Purpose | Information returned | Access requirements | Limitations |
| --- | --- | --- | --- | --- |
| [list_tests](integration/operation_manifest.json) | Find executable tests and non-executable proposals for review. | [Bounded catalogue records.](schemas/integration-catalogue-list.schema.json) | Authorised catalogue review | Does not establish coverage or applicability. |
| [get_test](integration/operation_manifest.json) | Find the metadata and original source for an exact AAET ID. | [One record and its source locators.](schemas/integration-test-detail.schema.json) | Authorised catalogue review | Does not return evaluator answers or run a test. |
| [draft_selection](integration/operation_manifest.json) | Prepare a proposed selection of tests for human review. | [Draft selection, including executable and proposal-only records.](schemas/selection-plan.schema.json) | Authorised catalogue review | Does not approve or execute tests. |

### Cross-repository guidance and evidence retrieval

| Operation | Purpose | Information returned | Access requirements | Limitations |
| --- | --- | --- | --- | --- |
| [route_task](integration/operation_manifest.json) | Identify primary and complementary knowledge domains for a task. | [Editorial domain suggestions.](schemas/federated-navigation.schema.json) | Authorised federated review | Does not establish applicable tests, priority or coverage. |
| [search_guidance](integration/operation_manifest.json) | Find authorised guidance in the pinned cross-repository benchmark. | [Verified citation locators.](schemas/federated-navigation.schema.json) | Authorised federated review | Does not return source passage text or establish answer correctness. |
| [lookup_record](integration/operation_manifest.json) | Find an exact source or record identifier within a named review scope. | [Scoped record locators and any ambiguity.](schemas/federated-navigation.schema.json) | Authorised federated review | Does not establish equivalence between identifiers or provide evaluator answers. |
| [check_citations](integration/operation_manifest.json) | Check citation identity against authorised pinned Git metadata. | [Citation verification results.](schemas/integration-citation-check.schema.json) | Authorised federated review | Does not establish whether evidence supports a claim or is sufficient. |

### Calibration review and regression management

| Operation | Purpose | Information returned | Access requirements | Limitations |
| --- | --- | --- | --- | --- |
| [inspect_report](integration/operation_manifest.json) | Review an existing authorised synthetic calibration report. | [Calibration report metadata and verdicts.](schemas/calibration-review.schema.json) | Authorised calibration review | Does not assess a new product, authenticate evidence or establish conformance. |
| [compare_calibration](integration/operation_manifest.json) | Compare two authorised calibration reports with matching declared configurations. | [Comparison results, including incompatibilities.](schemas/calibration-comparison.schema.json) | Authorised calibration review | Does not make incompatible results comparable or approve a release. |
| [draft_retest](integration/operation_manifest.json) | Prepare an exact-case retest selection using an authorised prior report. | [Draft retest plan.](schemas/calibration-retest-plan.schema.json) | Authorised calibration review | Does not authorise or execute the retest. |

### Private assessment-record review

| Operation | Purpose | Information returned | Access requirements | Limitations |
| --- | --- | --- | --- | --- |
| [review_assessment_record](integration/operation_manifest.json) | Review the structure of an authorised private assessment record and its evidence links. | [Structural review and recorded gaps.](schemas/assessment-record-review.schema.json) | Authorised private assessment review | Does not authenticate evidence or make release or compliance decisions. |

## Further reading

- [Testing and evidence guidance](guidance/Testing_and_Evidence.md) and [user evidence guide](AAET_User_Evidence_Guide.md): planning observations and research with people.
- [Test registry](catalogue/test_registry.json) and [definitions and selection](integration/TEST_DEFINITIONS_AND_SELECTION.md): exact IDs, canonical locators and selection metadata.
- [Test definition manifest](catalogue/test_definition_manifest.json): controlled evaluation metadata; not an answer key.
- [Proposal dispositions](catalogue/pilot03_disposition.json) and [relationships](catalogue/proposal_relationships.json): current status and related cases, not coverage mappings.
- [Requirements mapping](catalogue/requirements_mapping.json): provisional LGIR+S, POUR+S and functional contexts.
- [Test management](integration/TEST_MANAGEMENT.md): evidence, findings, regression and human-owned decisions.
- [Final integration readiness](integration/FINAL_READINESS.md) and [release handoff](integration/RELEASE_HANDOFF.md): permissions, operation contracts and versioned distribution.

Maintenance: this view is generated from the current registry, definition metadata, requirements mapping and operation manifest plus separately reviewed plain-English descriptions. Review source changes before updating the editorial pins; regenerate with `python aaet_rule_descriptions.py --write` and verify with `python aaet_rule_descriptions.py --check`. See [AGENTS.md](AGENTS.md).
