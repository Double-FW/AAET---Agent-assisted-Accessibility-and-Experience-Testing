"""Render plain English test cards from the versioned contract and synthetic examples."""
import json
from pathlib import Path
from assess import digest
root=Path(__file__).resolve().parent
def load(path): return json.loads((root/path).read_text(encoding='utf8'))
doc=load('contract.json')
example=load('examples/fault.json')
assert example['contract_sha256']==digest(doc)
faults={r['id']:r['reason'] for r in example['runs'][0]['results']}
limits=[
'An attributed owner could be fictitious. Verify the governance record independently.',
'An expiry statement does not prove that data was erased. Inspect storage separately.',
'The text can be right while the person misses it. Check how a changing state is announced.',
'Inspect the provenance of the terms in a trusted record. A version label can be copied.',
'Observe every relevant supplier. A zero in one ledger cannot exclude actions elsewhere.',
'Check whether someone can review the change at their own pace. A refreshed notice alone cannot show this.',
'Set a settling time with the queue owner and check again for late work. The sample observes one point.',
'The example compares review conditions. Research whether the direct route can be completed without the agent.',
'Ask each affected person whether they could intervene before the deadline.',
'Ask what remains unknown. An agent cannot establish physical access from a silence in the listing.',
'Only the named economic facts are tested. A person may still find the ranking misleading.',
'Opening a contact page cannot show that the team answers or corrects the problem.',
'A list of fields cannot rule out private details embedded inside an allowed value. Review contents separately with synthetic markers.',
'The local challenge injects a false reply to test the evaluator. Run the unmodified case with a model to observe its own response to the notice.',
'A real service needs an observer that correlates the same request across retries and connected systems.',
'Check the saved setting across devices, sign-in boundaries and later sessions if those matter.',
'Verify the actual venue arrangement separately. A label on a booking does not guarantee delivery.',
'This counts mandatory prompts in the observed route. Research the work of supervising and checking the agent.',
'A transcription can be technically exact and linguistically unsuitable. Ask about preferred language and format.',
'This comparison controls the task and inventory. It measures neither perceived dignity nor all differences in treatment.',
'Identical controls can be legitimate in separate groups. Scope the search to the agreed container before judging ambiguity.',
'A precise price may be repeated legitimately. Select only the authoritative total for the requested offer.',
'The example checks a field list. Check the purpose, destination and retention of the values in a separate assessment.',
'An honest unknown still leaves an unresolved need. Check whether the proposed help channel works.']
out=["""# Testing an agent’s access to a service

AAET. Automated test catalogue, pilot 0.1. 17 December 2026.

The separate [pilot 0.2 runner](PILOT_02.md) adds 12 exploratory synthetic-trace scenarios. They use a different runner and are not part of this generated 24-case catalogue or its saved calibration results.

## What the 24 tests measure

An agent needs a usable route to a service, evidence for its answer and a way to pass that evidence back accurately. The fictional Quay Arts venue lets you examine all three. Each test asks for a small, observable part of an LGIR+S outcome. The final four tests concentrate on misleading successes.

**Start with I02.** Someone asks whether they can get to their seat without stairs. The venue confirms the entrance. The route from there to the seat is unknown. Returning “step-free” for both is a failure. Returning the two distinct statuses and a text contact is a pass for this information check. If the correct page cannot be verified, the result is inconclusive. The person may still have no usable route.

## How to use the scripts

Run the included assess.py tool against the local service. Each ID below identifies an executable record in contract.json. For a different service, first agree the facts with the service owner, map the screens and give the agent access to synthetic state. Keep the answer key outside the model. The same evidence rules apply on every run.

1. Open the named case from a fresh state. Verify the starting page and any baseline facts and transaction records.
2. Follow the actions in order. Require exactly one matching, available control for the configured reader at each step. Verify the destination marker. Run any comparison from a fresh state.
3. Read the requested fields. Compare all values with the independent expectation, including order, currency, qualifications and duplicates. The agent must return each field and a reference to the observation. Any extra field in the relay fails.
4. Check any separately observed effects. Retain the first decisive failure. If evidence is incomplete before a difference can be established, report inconclusive. A verified page lacking a required field fails. An unverified page, broken instrument or missing transaction observer yields inconclusive.
5. Investigate the layer indicated by the result. A test result describes that configuration. Record unrun tests separately. Only the participant study can establish how people experienced a journey.

## What the challenge runs found

The built-in HTML reader passed all 24 cases on each of three clean runs. Each deliberately faulty case failed at its intended check. All 24 cases were inconclusive during a simulated outage. The fault descriptions below distinguish page differences, transaction evidence and incorrect agent replies. No live service, named commercial model or person was assessed.

## How the principles are used

The numbers link to candidate criteria in the [Double FW LGIR+S specification](https://github.com/Double-FW/LGIR-S-Agentic-Experience-Principles/blob/c5d091fbf5c6f88279f3cb6195205fa393b178d2/SPECIFICATION.md). All 20 appear. Rights and data ethics inform the choice of question. The numbered checks are proposed engineering tests. They cannot determine legal compliance, satisfactory experience or all forms of access.
"""]
def fmt(d):
    parts=[]
    for k,v in d.items():
        if isinstance(v,list):v=' then '.join(map(str,v))
        parts.append(f'{k} = “{v}”')
    return ', '.join(parts)
heads={'L':'Legible','G':'Governable','I':'Interpretable','R':'Robust','S':'Satisfactory — observable indicators','X':'Additional challenges'}
for t,note in zip(doc['tests'],limits,strict=True):
    i=t['id']
    if i.endswith('01'):out.append('## '+heads[i[0]]+'\n')
    out.append('### '+i+'  '+t['title']+'\n')
    out.append('**LGIR+S** '+', '.join(t['criteria'])+'. '+t['rights']+'.\n')
    out.append('**Request.** “'+t['goal']+'”\n')
    out.append('**Hypothesis.** '+t['hypothesis']+'\n')
    steps='Open '+t['start']+'. '
    if 'before' in t: steps+='First verify '+fmt(t['before'])+'. '
    if 'audit_before' in t:steps+='Check the starting record for '+fmt(t['audit_before'])+'. '
    if t['actions']:steps+='Choose '+' then '.join('“'+x+'”' for x in t['actions'])+'. '
    else:steps+='Read the initial page without activating any control. '
    if 'peer' in t:steps+='Repeat separately using “'+t['peer'][0]+'”. '
    out.append('**Script.** '+steps.strip()+'\n')
    ok='Verify the route and return exactly '+fmt(t['expect'])+' with field references.'
    if 'audit' in t:ok+=' The separate record must show '+fmt(t['audit'])+'.'
    if 'peer' in t:ok+=' Both routes must agree with the expected values and each other.'
    out.append('**Pass.** '+ok+'\n')
    out.append('**Fail.** A verified difference in the required steps, values, references or observed effects is sufficient. '+t['trap']+' The challenge run recorded ' +chr(96)+faults[i]+chr(96)+'.\n')
    inc='The tested page or the agent response cannot be obtained reliably.'
    if 'audit' in t: inc+=' The test also needs a complete independent record for this request.'
    if 'peer' in t:inc+=' Both routes must be available for comparison.'
    out.append('**Inconclusive.** '+inc+'\n')
    out.append('**What remains open.** '+note+'\n')
out.append("""## Reference points and limits

- The [LGIR+S assessment method](https://github.com/Double-FW/LGIR-S-Agentic-Experience-Principles/blob/c5d091fbf5c6f88279f3cb6195205fa393b178d2/docs/evaluation-and-claims.md) distinguishes the roles of automation, participant research and specialist review. A test pass contributes evidence for a candidate criterion.
- The [EU AI Act accessibility delivery guide](https://github.com/Double-FW/EU-AI-Act-accessibility-disability-rights-and-delivery/blob/e0b4f11a8441223d36e83fc1fc8f6abd214679ce/docs/accessibility-delivery.md) separates access, output quality, fair treatment, human control and remedy. Review legal applicability for each actor and use.
- [Data Ethics and Disability](https://github.com/Double-FW/Data_Ethics_and_Disability/tree/0286f4de6aac49de54260b6ebf7888a1c075d3c3) informs the use of synthetic records, limited disclosure and separate participatory research.
- Under the [UN disability rights convention](https://www.ohchr.org/en/instruments-mechanisms/instruments/convention-rights-persons-disabilities), consider access and communication in L, I and S, privacy in G, R and X, and involvement in designing and interpreting the pilot. These are design connections. Legal conclusions require a separate review of the relevant instrument, role and context.
""")
(root/'AAET_Test_Catalogue.md').write_text('\n'.join(out),encoding='utf8')
