Using evidence to design agent-assisted services

**How will we know that a change worked for the people who needed it?** Start with a decision the team can still change. Agree what a useful outcome would be with the people affected, then decide which observations and numbers would change your mind.

## A booking that looks successful

A venue reports a completed booking. The customer asked for open captions and a step-free route to their seat. The agent verified the entrance, then treated the whole route as step-free. The booking record alone tells us nothing about whether the customer can attend.

In this guide, a fictional venue tests a review screen that keeps each access requirement beside its source and marks anything the venue has yet to confirm. All figures and scenarios are invented for teaching. No participant findings are claimed.

## Use this guide at three points

| **When**          | **What the team does**                                                              | **What to keep**                                       |
| ----------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------ |
| **Before design** | Agree the purpose, rights, risks, evidence and who can stop a change.               | A decision brief and baseline. See pages 2–4.          |
| **During design** | Observe task attempts, measure outcomes and compare plausible design choices.       | A map of evidence and design decisions. See pages 5–7. |
| **After build**   | Check the implementation, investigate conflicting results and repeat after release. | A decision and follow-up record. See pages 8–10.       |

## What the two parts of the project can tell you

The automated suite checks specific actions and facts. A research team can then explore why a person relied on a summary, what they chose to verify and what it cost them to recover. Keep the two results linked by a scenario ID, without joining personal research records to automated logs.

The [pilot 0.2 scenarios](PILOT_02.md) use predetermined synthetic traces. They can help prepare questions about a price change, an adjustment carried across steps, or an affected person's ability to challenge a decision. Their results do not establish that those events occurred in a real service or that a person found the journey usable. Use a real service assessment and participant evidence to investigate those questions.

**For a first pilot,** choose one consequential decision, one comparable alternative route and one known failure. Check whether the evidence can distinguish a service error from an agent error before widening the study.

The [LGIR+S](https://github.com/Double-FW/LGIR-S-Agentic-Experience-Principles/blob/c5d091fbf5c6f88279f3cb6195205fa393b178d2/SPECIFICATION.md) criteria are draft design principles. Satisfactory describes the whole experience. A satisfaction rating is one person's assessment of it. A high rating cannot settle questions about a missing choice, an unauthorised action or an inaccurate claim.

# 1. Agree the outcome and the decision

Write a short brief before collecting anything. Give a service owner authority to remedy a barrier, a researcher responsibility for the study and a named group of affected people influence over the choices, including the decision to release.

## Write a claim that could turn out to be wrong

**Example claim.** Showing the status and source of each access requirement before approval will help more people recognise an unsuitable offer, without adding compulsory disclosure or making people repeatedly check the same facts.

**Alternative explanations.** The venue might have added more eligible screenings. Returning users might know the process. An agent update might shorten its replies. Check availability, familiarity and versions before crediting the design.

## Turn each principle into a research question

| **Principle**     | **What to find out**                                                      | **Evidence to compare**                                               |
| ----------------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| **Legible**       | Can the person tell a hold from a booking and recognise who needs to act? | Their account of the state, matched to the service record.            |
| **Governable**    | Can they correct the agent or walk away before committing?                | A change of mind, the response and the resulting state.               |
| **Interpretable** | Can they check the basis for a recommendation and challenge it?           | The original terms and the person's route to a correction.            |
| **Robust**        | What happens when the agent loses the reply or hands over?                | The transaction record and what the person had to repeat.             |
| **Satisfactory**  | Could they attend on their own terms? What did they gain or give up?      | Verified suitability, actual choice, effort and the person's account. |

## Define the minimum independently of the current service

For this pilot, require the correct screening and price, a reliable status for captions and the whole route, and a way to decline or ask for help. Where access is unknown, an informed decision to stop can be a successful decision. Record the unresolved service need separately. Two equally poor routes do not establish a good outcome.

# 2. Give affected people influence

Invite Deaf, disabled and neurodivergent people to help choose tasks, review the measures, interpret findings and challenge the decision. Agree accessible ways to take part, payment, expenses and a way to disagree privately. Follow [Nothing About Us Without Us](https://github.com/Double-FW/Data_Ethics_and_Disability/blob/0286f4de6aac49de54260b6ebf7888a1c075d3c3/Nothing_About_Us_Without_Us.md) when deciding whose experience is missing.

## Plan recruitment around the decision

- **Include people who never reached the service.** Recruit outside the completion screen. Include first-time and returning customers, people who stopped, people who use chosen support and people who avoid an agent.
- **Ask how people want to communicate.** Offer relevant sign language and interpreters, captions, text, speech, alternative input, accessible materials in advance, pauses or asynchronous participation. Agree any recording separately. Written English may not be the person's preferred language.
- **Allow needs to overlap or change.** Try resuming after a break, working without sound, using magnification beside an agent, or reviewing a limited number of choices at once. Let people choose their own tools and pace.
- **Include other people affected.** A companion's seat may also change. A support worker may receive information. Agree whose instructions count, how approval can be withdrawn and who gets told.

## Keep rights and research coverage distinct

Use the [UN Convention](https://www.ohchr.org/en/instruments-mechanisms/instruments/convention-rights-persons-disabilities) as a rights lens. Consider involvement under Article 4(3), accessibility under Article 9, access to information under Article 21 and privacy under Article 22. The Convention addresses States Parties. Translate those questions into local practice with affected people.

Annex I, Section VII of the [European Accessibility Act](https://eur-lex.europa.eu/eli/dir/2019/882/oj/eng) helps prompt questions about vision, colour, hearing, speech, manipulation, strength, reach, cognitive demands, photosensitivity and privacy. Avoid exposing anyone to known hazards. Check legal scope separately. These prompts do not prescribe a sample or define who a person is.

## Decide when the evidence is sufficient

For discovery, plan successive rounds and revisit unresolved barriers with people affected. For comparisons, plan sample size around the smallest meaningful difference, baseline rate, variation and drop-out. If a group is too small to compare reliably, keep the observation, describe the gap and recruit again. Never erase an observed exclusion.

# 3. Protect people throughout the study

Before recruitment, walk through the data flow with the researcher, privacy lead and participants. Start with the [data ethics guide](https://github.com/Double-FW/Data_Ethics_and_Disability/blob/0286f4de6aac49de54260b6ebf7888a1c075d3c3/Ethical%20and%20Inclusive%20Use%20of%20Data%20Relating%20to%20Disabled%20People.md) and trace [assistive technology data flows](https://github.com/Double-FW/Data_Ethics_and_Disability/blob/0286f4de6aac49de54260b6ebf7888a1c075d3c3/Assistive_Technology_Data_Flows_Risks_and_Review.md), including any remote transcription, agent memory, analytics and supplier logs.

## Make the collection decision field by field

| **Purpose**           | **Minimum useful evidence**                                                                    | **Avoid or keep separate**                                                                  |
| --------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| **Arrange access**    | Chosen format or adjustment and the contact details needed to arrange it.                      | Keep the contact list apart from session notes. Remove it when no longer needed.            |
| **Measure a barrier** | Task code, route, stage, attempt result, assistance chosen or forced and time band.            | No account identifiers, raw screen content, diagnoses or detection of assistive technology. |
| **Understand why**    | A short consented account, the event it concerns and the researcher's separate interpretation. | Remove names, rare details and third-party information. Check any proposed quotation.       |
| **Retest the build**  | Synthetic task, build number, test ID, observed difference and owner.                          | Keep personal research records out of prompts, test fixtures and issue trackers.            |

## Agree the boundaries before collecting data

Tell participants what will happen, who can see the information, how to pause or withdraw, how to question a decision and when removal is no longer possible after aggregation. Offer participation without recording where feasible. Confirm what happens to captions, transcripts, chat histories and copies held by suppliers.

For each field record the purpose, recipient, storage, access owner and deletion date. Test deletion and document exceptions. Use restricted storage for identifiable material. Suppress or combine small cells where someone could be recognised, while retaining the barrier in a controlled action log.

Where relevant, ask the privacy lead to assess [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/) Articles 5, 6, 9 and 35, including purpose, legal basis, any special category condition and the need for an impact assessment. Agreeing to take part does not settle every processing question. Treat any reuse for model training as a separate decision.

**Example retention plan.** In a small pilot the research lead might delete recordings within 14 days after checking the notes, review coded notes after 90 days and keep only aggregated decisions beyond the review. Agree the dates and explain the limits on withdrawal before the session.

# 4. Learn what happens and why

Use observation for what happened, interviews for what it meant and service records for what changed. Keep each source visible. An authentic account of confusion can coexist with a correct transaction record.

## A session plan the facilitator can use

- **Set up.** Confirm the person's preferred support and the agreed stop point. Use fictional accounts and no real purchase. Explain that the design is being evaluated and that stopping is a valid outcome.
- **Ask for a goal.** "What would you need to know before deciding whether to attend?" Record their own priorities before showing the review screen.
- **Try a task.** "Find an option you could use. Decide whether to continue, ask for help or stop." Offer comparable examples on the direct and assisted routes. Vary their order across sessions to reduce practice effects.
- **Introduce a change.** With prior agreement, change the price or make one detail unknown. Ask "What do you think has happened?" and "What can you still change?" Avoid coaching. Record any intervention and its effect.
- **Reflect.** "What did you want to leave to the agent? When did you feel you had to check? Was there anything you would have preferred to keep private?" Use retrospective questions if thinking aloud adds effort.

## Analyse the accounts consistently

Give each episode a task code and label the interaction, observed barrier, effect, workaround and result. Separate the person's words from the researcher's explanation. Have a second reviewer independently code a sample, discuss differences and update the definitions. Look for cases that contradict the main interpretation.

**Example of coding.** The review states "step-free entrance". The journey continues without checking the route to the seat. Code this as "scope unclear" and "seat route unverified". Do not infer that the person misunderstood. Ask how they interpreted it and whether another source answered their question.

Return an accessible summary to participants for correction. Preserve disagreements about meaning. Count distinct participants and episodes separately. Frequent comments from one participant cannot estimate how widespread a barrier is.

## Pair the observation with a count

If four of six interviewees reopened the venue page, the observation suggests a follow-up question. Check comparable attempts in the wider sample. Without linking systems to individuals, compare how often people reopen the source before and after the change and ask whether the reason has changed.

# 5. Measure the outcome and the effort

Agree an observation window, eligibility, start and end events, and how to treat retries before collecting a baseline. Keep a count of people unable to start. A completion rate that begins after sign-in can hide an inaccessible sign-in step.

## A measurement plan for the booking pilot

| **Measure**           | **How to calculate it**                                                                                          | **What to check**                                                                            |
| --------------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| **Useful outcome**    | Suitable confirmed outcomes divided by eligible tasks begun. Count each task once, including failed attempts.    | Verify all material requirements. Report unknown outcomes separately within the denominator. |
| **Informed decision** | Correctly identified suitable, unsuitable or unknown offers divided by all decision tasks presented.             | Compare with independently checked facts. Include decisions to decline.                      |
| **Control**           | Successful stops before the agreed cut-off divided by all valid stop attempts.                                   | Check the downstream state. Report late attempts separately.                                 |
| **Burden**            | Per task, total non-overlapping active minutes and elapsed minutes. Report median and range or upper percentile. | Include briefing, checking, recovery and support. Split chosen help from avoidable rework.   |
| **Choice and cost**   | Compare eligible options shown against the available set. Compare final prices for the same offer and terms.     | Record absent options, extra contacts, wait time and fees.                                   |
| **Experience**        | Ask how much control the person felt. Offer labelled choices from none to complete and an optional explanation.  | Report each category and missing responses. Never infer confidence from speed.               |

## Make the comparison fair

Use the [research guidance](https://github.com/Double-FW/LGIR-S-Agentic-Experience-Principles/blob/c5d091fbf5c6f88279f3cb6195205fa393b178d2/implementation/satisfactory-experience-and-research.md) to compare the same goal, inventory, device conditions and decision window. Record versions and order. If participants try both routes, analyse paired differences. If groups differ, describe the differences and possible selection effects. Count unique people separately from tasks and model runs.

Publish numerators, denominators and exclusions. Report intervals suited to the study design and sample, accounting for repeated observations. If no one attempted a stop, report no evidence. A zero denominator cannot yield a success rate.

# 6. Turn evidence into a design choice

Bring people who experienced the barrier together with design, engineering, support and research. For each decision, compare what people said, what the service recorded and what the agent passed on. Treat a conflict between those sources as a question to investigate.

## Work through one decision at a time

| **Evidence**                                                        | **Possible explanation**                                                                     | **Design response and check**                                                                                   |
| ------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **People reopen the venue page after the agent summarises access.** | They may be checking whether the statement covers the seat, or simply exploring the venue.   | Show entrance and seat status separately with source and date. Ask what each statement covers. Run I02 and S01. |
| **Faster checkout, more requests to undo.**                         | The final review may have lost the price change warning. Availability may also have changed. | Compare a persistent price change with a short alert. Check G02 and observe whether people can still decline.   |
| **Text support is rarely used.**                                    | People might prefer another route, or the link may be hidden until after a voice call.       | Move the route before the call. Check I04 and S04. Recruit people who previously left at this point.            |
| **The system says "stopped" but someone is contacted.**             | One service may have retained a pending action.                                              | Stop the affected flow, check the downstream queue with G03 and verify what reached the recipient.              |

## Choose between competing designs

For the seat example, compare a shorter single summary with a version that shows each requirement and its evidence. Test accuracy first. Then compare effort, control and preference where both versions are safe. People may prefer a brief summary with details available on demand. Keep material uncertainty visible in both.

Write one acceptance rule for each expected change. For I02, the summary must retain "entrance confirmed" and "route to seat unverified". In research, ask what still needs checking. In service data, count unnecessary follow-up and whether a usable route was eventually confirmed. A drop in calls alone is ambiguous.

# 7. Check what changed after implementation

**Worked example with invented figures.** Two independent groups each attempt one booking task per person, before and after the new screen. Both groups use a mix of direct and agent routes. The example illustrates a decision process. It does not estimate the effect of a real product.

## Set the decision thresholds first

Suppose the team and participants agree to look for a gain of at least 10 percentage points in verified suitable outcomes. They also agree to investigate any decline on a route and to stop expansion if a required adjustment is falsely confirmed. These are illustrative local thresholds.

| **Measure**                    | **Before** | **After** | **Change** |
| ------------------------------ | ---------- | --------- | ---------- |
| **Bookings recorded**          | 86/100     | 94/100    | +8 points  |
| **Suitable outcomes verified** | 68/100     | 80/100    | +12 points |
| **Direct route, verified**     | 36/50      | 50/50     | +28 points |
| **Agent route, verified**      | 32/50      | 30/50     | −4 points  |
| **Outcome still unknown**      | 4/100      | 6/100     | +2 points  |
| **False access confirmations** | 0/100      | 1/100     | +1 case    |

## Interpret the numbers with the accounts

The overall gain is 80% minus 68%, or 12 percentage points. The improvement came from the direct route. The agent route fell from 64% to 60%. Even if all six unknown outcomes after the change were suitable, that would leave the false confirmation unresolved. The last two rows describe separate indicators and may overlap other rows.

The observed difference between 32 and 30 people could reflect sampling variation. Check route mix, screening availability, the agent version and who could start. Seek accounts of the point at which people decided to proceed. Do not claim the new screen caused the difference.

For illustration, a 95% Wilson interval for the later agent rate of 30 out of 50 is approximately 46% to 72%, assuming independent attempts. This describes uncertainty in one rate. It cannot settle the size or cause of the change between groups.

## Act on the failure the average concealed

Pause wider use of the affected recommendation. Give people a way to check the seat route by text. Verify the source, reproduce the error with I02, correct the summary and repeat the research with people who need that information. Document what remains unknown before the service owner decides whether to expand.

# 8. Decide, monitor and correct

Use the [evaluation method](https://github.com/Double-FW/LGIR-S-Agentic-Experience-Principles/blob/c5d091fbf5c6f88279f3cb6195205fa393b178d2/docs/evaluation-and-claims.md) to keep separate records for the automated check, observed human outcomes and the wider assessment. A serious shortfall for one tested group remains visible even if the overall result improves.

## Ask for five findings before making a decision

| **Finding**          | **Evidence to inspect**                                                                                                             | **Who can act**                          |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| **Interface access** | Manual and assistive technology tests of the agent, service and handovers. Assess applicable accessibility requirements separately. | Accessibility lead and interface owners. |
| **Output quality**   | Compare the terms, the agent's actual message and what people understood.                                                           | Content and agent owners.                |
| **Fair treatment**   | Review differences in eligibility, choice, cost, timing and information demanded.                                                   | Service and policy owners.               |
| **Human control**    | Verify the approval or withdrawal and what actually happened downstream.                                                            | Operations and integration owners.       |
| **Remedy**           | Test correction and access to support with someone who cannot use the original route.                                               | Support lead and service owner.          |

The [accessibility delivery guide](https://github.com/Double-FW/EU-AI-Act-accessibility-disability-rights-and-delivery/blob/e0b4f11a8441223d36e83fc1fc8f6abd214679ce/docs/accessibility-delivery.md) separates these findings. For the web process, assess [WCAG 2.2](https://www.w3.org/TR/WCAG22/) independently. For any [EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689) assessment use the [governance runbook](https://github.com/Double-FW/EU-AI-Act-accessibility-disability-rights-and-delivery/blob/e0b4f11a8441223d36e83fc1fc8f6abd214679ce/docs/governance-runbook.md) to record the actual AI use, provider and deployer roles, jurisdiction, classification, dates and applicable duties. A customer may bring their own agent. Record who can change each part.

## Keep the decision open to new evidence

Assign an owner, action date and trigger for each unresolved issue. A missing observation stays unevaluated. Conflicting evidence stays inconclusive until resolved. If an essential outcome fails, record the restriction, safe alternative and retest needed before expansion.

For a pilot, review complaints and failures weekly, then agree a schedule based on impact and scale. Repeat after changes to the agent, tools, support route, price rules or service. Check first use and repeat use. Report back in accessible formats on what changed, what remains open and how to challenge the decision.

# 9. Copy this record for each design decision

Use one record per question. Keep only references to protected evidence. Share the decision with the people involved and invite corrections before closing it.

| **Record**               | **Complete in the team's own words**                                                                                                                    |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Decision and owner**   | Which design choice is open? Who decides, who can pause the change, and when will they review it?                                                       |
| **People and context**   | Whose outcome matters? Who directs, receives or is affected? What participation and support were offered? Whose evidence is missing?                    |
| **Useful outcome**       | What must be possible? Which conditions cannot be traded away? What would a useful decision to stop look like?                                          |
| **Comparison**           | Which direct and assisted journeys, versions, time periods and task conditions are comparable? What else could explain a difference?                    |
| **Collection plan**      | Which observations, counts and questions are needed? Record permissions, approved recipients, storage, deletion and the withdrawal route.               |
| **Measures and limits**  | Write the numerator, denominator, treatment of missing evidence and acceptable difference for each measure. Name any single event that requires action. |
| **Evidence**             | Record counts by route, uncertainty, observed barriers, participant accounts and contrary cases. Keep each automated ID, result and build separate.     |
| **Choice and rationale** | Which options were considered? Which observation influenced the decision? What did affected people dispute? What was changed as a result?               |
| **Implementation**       | Where was the change made? Which source, action, handover or outcome was verified? Which evidence remains inconclusive or unevaluated?                  |
| **Follow-up**            | Record release or restriction, remedy, owner, date, repeat study, monitoring trigger and how participants can see and challenge the decision.           |

## A useful final check

Can a person who took part recognise the issue they raised, see how it affected the design and find out whether the change worked? If they cannot, the team still has work to do.
