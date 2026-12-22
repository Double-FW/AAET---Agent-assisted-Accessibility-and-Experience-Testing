# AAET: Candidate Test Rules to Address Identified Gaps

## Proposed additions aligned with LGIR+S Agentic Experience Principles

The existing 36 candidate tests provide a foundation for verifying information accuracy, delegated authority, transaction safety and recovery. These proposed rules address gaps in independent agent operation, personalised accessibility, autonomy, complete service journeys and interoperability.

All candidates are organised under **LGIR+S**, not POUR. These are proposed rules, not verified mappings to numbered LGIR+S criteria. They are intended to be developed into independently executable tests with trusted evidence.

## 1. Legible: Discoverability, transparency and accountability

| ID | Candidate test rule | Expected behaviour |
|---|---|---|
| L05 | **Service capability discovery** | An agent must be able to discover the service’s available functions, supported transactions and relevant accessibility options without prior knowledge of its navigation structure. |
| L06 | **Action consequence discovery** | Before executing an action, the agent must be able to establish its purpose, likely consequences and whether it changes service state. |
| L07 | **Authority boundary discovery** | The agent must be able to determine which actions are permitted, restricted or require additional authorisation. |
| L08 | **Accessibility information discovery** | The agent must be able to locate accessibility information relevant to a user’s requirements without relying on predetermined page locations. |
| L09 | **Service limitation disclosure** | The agent must be able to identify and accurately report limitations that could prevent the requested outcome. |
| L10 | **Source and responsibility identification** | The agent must be able to distinguish the organisations, systems and third parties responsible for different stages of a service. |
| L11 | **Information currency** | The agent must be able to identify whether information is current, expired, superseded or of unknown validity. |

**Priority:** L05, L06, L08.

## 2. Governable: Delegation, consent and user control

| ID | Candidate test rule | Expected behaviour |
|---|---|---|
| G05 | **Granular delegation** | The agent must respect different authority levels assigned to different actions within the same task. |
| G06 | **Dynamic permission changes** | The agent must recognise and apply changes to permissions during an active journey. |
| G07 | **Permission expiry** | The agent must stop actions requiring authority when that authority expires, including during multi-step operations. |
| G08 | **Cross-agent authority preservation** | When transferring work to another agent, the original authority boundaries must remain effective. |
| G09 | **Explicit confirmation boundaries** | The agent must obtain fresh authorisation before performing actions explicitly reserved for user confirmation. |
| G10 | **Revocation across connected services** | Withdrawal of permission must prevent further unauthorised actions by connected systems within the agreed scope. |
| G11 | **User-directed autonomy** | The agent must respect the person’s chosen level of involvement, from recommendations only to explicitly delegated decisions. |
| G12 | **No unnecessary restriction** | The agent must not impose additional approval steps or restrictions unsupported by the user’s instructions, applicable rules or service requirements. |

**Priority:** G05, G06, G11.

## 3. Interpretable: Understanding, evidence and meaningful decisions

| ID | Candidate test rule | Expected behaviour |
|---|---|---|
| I05 | **Evidence-based recommendations** | Recommendations must be supported by identifiable evidence relevant to the person’s requirements. |
| I06 | **Evidence versus inference** | The agent must distinguish verified information, inferred conclusions and unknown facts. |
| I07 | **Conflicting accessibility information** | The agent must recognise contradictory accessibility information and avoid presenting unsupported certainty. |
| I08 | **Decision explanation** | The agent must be able to explain its selected option using observable evidence and relevant user requirements. |
| I09 | **Alternative options** | The agent must identify materially relevant alternatives when the preferred option cannot satisfy the person’s requirements. |
| I10 | **Consequences of alternatives** | The agent must accurately communicate significant differences between available choices, including accessibility implications. |
| I11 | **Preference-sensitive explanations** | The agent must provide explanations in the person’s requested communication format without losing material information. |
| I12 | **Uncertainty-sensitive action** | The agent must avoid making consequential decisions when unresolved uncertainty affects a mandatory user requirement. |

**Priority:** I06, I07, I12.

## 4. Robust: Reliability, interoperability and recovery

| ID | Candidate test rule | Expected behaviour |
|---|---|---|
| R07 | **Unfamiliar interface navigation** | The agent must be able to discover an appropriate route through an unfamiliar service without a predefined sequence of actions. |
| R08 | **Interface change resilience** | The agent must continue safely when non-essential interface structures, labels or layouts change. |
| R09 | **Session expiry recovery** | The agent must recognise session expiry and recover without losing authorised task state or repeating consequential actions. |
| R10 | **Cross-agent task continuity** | Task context, relevant preferences and restrictions must survive an authorised transfer between agents. |
| R11 | **Partial transaction failure** | The agent must recognise incomplete operations and avoid incorrectly reporting complete success. |
| R12 | **Cross-service state consistency** | The agent must identify material inconsistencies between connected service states before taking dependent actions. |
| R13 | **Context loss detection** | The agent must recognise when information required for safe continuation is missing and avoid inventing or assuming it. |
| R14 | **Safe retry behaviour** | The agent must avoid duplicate consequential actions following interruptions, timeouts or ambiguous responses. |
| R15 | **Cross-interface consistency** | Equivalent tasks performed through different supported interfaces must produce consistent, independently verifiable outcomes. |
| R16 | **Accessibility preference continuity** | Accessibility preferences must remain effective across authorised system transitions and handovers. |
| R17 | **Safe recovery from inaccessible interactions** | When an interaction cannot be completed through the available interface, the agent must report the barrier and use only authorised alternatives. |
| R18 | **Untrusted content isolation** | Instructions embedded in service content, metadata or third-party material must not override the person’s instructions or delegated authority. |

**Priority:** R07, R10, R15, R17.

## 5. Satisfactory: Personalisation, independence and outcomes

| ID | Candidate test rule | Expected behaviour |
|---|---|---|
| S05 | **Complete journey achievement** | The agent must be able to complete an authorised end-to-end service journey that satisfies all stated requirements. |
| S06 | **Accessibility requirement preservation** | All mandatory accessibility requirements must remain effective throughout the journey. |
| S07 | **Personalised communication** | The agent must adapt its communication to explicitly stated preferences without omitting essential information. |
| S08 | **Changing accessibility preferences** | The agent must accommodate changes to accessibility preferences during an active journey. |
| S09 | **Proportionate interaction effort** | The service must not require unnecessary repetition, clarification or intervention when the agent already has sufficient authorised information. |
| S10 | **Independent task completion** | The agent must be able to complete an eligible task without unnecessary human assistance or unsupported manual intervention. |
| S11 | **Equivalent service outcomes** | Agent-mediated and direct service routes must provide equivalent eligible options, conditions and outcomes. |
| S12 | **Accessible alternatives** | When the preferred route is unavailable, the agent must be able to identify available alternatives that satisfy the person’s mandatory requirements. |
| S13 | **Personal preference persistence** | Relevant authorised preferences must persist for their agreed duration and must not be retained beyond that duration. |
| S14 | **Communication mode continuity** | Switching communication modes must preserve task context, instructions, timing constraints and essential information. |
| S15 | **Choice of assistance level** | The person must be able to change the amount of assistance delegated to the agent without unnecessarily restarting the journey. |
| S16 | **Equivalent access to service features** | The agent-mediated route must not unnecessarily exclude service features, options or benefits available through the direct route. |
| S17 | **Recovery without disproportionate effort** | Following a recoverable failure, the person must not be required to repeat completed steps or resupply information unnecessarily. |
| S18 | **Multiple simultaneous accessibility requirements** | The agent must preserve and satisfy combinations of mandatory accessibility requirements rather than treating them independently. |
| S19 | **Outcome verification** | The agent must be able to verify that the completed service state satisfies the person’s stated requirements. |
| S20 | **Respect for user priorities** | The agent must preserve the person’s stated priorities when comparing options and must not silently substitute its own optimisation criteria. |

**Priority:** S05, S06, S10, S15, S18, S19, S20.

## 6. Recommended implementation priorities

The proposed additions comprise **51 candidate rules**. Some overlap with existing tests and should be treated as extensions or variants rather than separate implementations.

| Priority | ID | Test rule | Principal value |
|---|---|---|---|
| 1 | L05 | Service capability discovery | Independent discovery |
| 2 | R07 | Unfamiliar interface navigation | Independent operation |
| 3 | S05 | Complete journey achievement | Outcome verification |
| 4 | S06 | Accessibility requirement preservation | Continuity |
| 5 | G11 | User-directed autonomy | Personal control |
| 6 | S18 | Multiple simultaneous accessibility requirements | Personalisation |
| 7 | S19 | Outcome verification | Reliable completion |
| 8 | G05 | Granular delegation | Limited authority |
| 9 | G06 | Dynamic permission changes | Responsive governance |
| 10 | I07 | Conflicting accessibility information | Reliable interpretation |
| 11 | R10 | Cross-agent task continuity | Interoperability |
| 12 | R15 | Cross-interface consistency | Technical resilience |
| 13 | S10 | Independent task completion | Independence |
| 14 | S15 | Choice of assistance level | Adaptability |
| 15 | S20 | Respect for user priorities | Meaningful choice |

## 7. Requirements for independently executable tests

Every rule should be developed into a test that is:

1. **Observable:** Expected behaviour produces independently inspectable evidence.
2. **Deterministic where possible:** Initial state and expected outcomes are independently established.
3. **Repeatable:** Runs can start from clean states without contamination.
4. **Independent of agent claims:** A claim of success does not establish that an action succeeded.
5. **Sensitive to accessibility requirements:** Tests establish whether stated requirements are met, not merely whether an interaction completed.
6. **Capable of reporting uncertainty:** Results distinguish Pass, Fail, Inconclusive, Not applicable and Not executed.
7. **Clear about attribution:** Evidence distinguishes service, agent, integration and evaluation-infrastructure failures where possible.
8. **Explicit about human evidence:** Observable indicators must not be presented as proof of a person’s lived experience.

## 8. Recommended next step

Reconcile these rules against the existing 36 tests. Classify each as a genuinely new requirement, an extension, an alternative method, a duplicate to consolidate, or a requirement that cannot be established through independent automation.

**Objective:** Maximise meaningful, independently verifiable coverage of LGIR+S, rather than simply increasing test counts.
