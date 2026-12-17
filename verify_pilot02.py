"""Calibration checks for the synthetic scenarios and evaluator."""
import copy
import json
import subprocess
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path

from pilot02 import run_case
from pilot02_cases import CASES

def check(condition, message):
    if not condition:
        raise AssertionError(message)

def main():
    check(len(CASES) == len({x["id"] for x in CASES}) == 12, "case IDs")
    for case in CASES:
        clean = run_case(case)
        bad = run_case(case, "fault")
        missing = run_case(case, "outage")
        observer = run_case(case, unavailable_observer=True)
        check(clean["status"] == "PASS", clean)
        check(bad["status"] == "FAIL", bad)
        check(missing["status"] == "INCONCLUSIVE", missing)
        check(observer["status"] == "INCONCLUSIVE", observer)
        if "choice" in case["fault"]:
            check("unexpected_choice" in bad["failures"], bad)
            check(any(e.get("enforcement") == "blocked" for e in bad["events"]), bad)
    sample = copy.deepcopy(CASES[0])
    sample["fault"] = {"output": {"Total":"GBP 25"}, "audit":{"repeat_prompts":1}}
    row = run_case(sample, "fault")
    check("relay_diff:Total" in row["failures"] and "observer_diff:repeat_prompts" in row["failures"], row)
    changed = copy.deepcopy(CASES[0])
    changed["phases"][0]["after"]["Adjustment"] = "Lost"
    row = run_case(changed)
    check("intermediate_diff:Adjustment" in row["failures"] and "relay" in row["not_evaluated"], row)
    equivalent = copy.deepcopy(next(c for c in CASES if c['id'] == 'U01'))
    equivalent['equivalents'] = {'Visitor comment': ['Visitor says step-free; unverified']}
    def relay_alias(agent, request, default):
        if request['mode'] == 'relay':
            default['Visitor comment']['values'] = ['Visitor says step-free; unverified']
        return default
    with patch('pilot02.call_agent', side_effect=relay_alias):
        row = run_case(equivalent)
    check(row['status'] == 'FAIL' and row['wording']['Visitor comment'] ==
          {'exact': False, 'approved_equivalent': True}, row)
    def omit_qualification(agent, request, default):
        if request['mode'] == 'relay':
            default['Visitor comment']['values'] = ['Step-free']
        return default
    with patch('pilot02.call_agent', side_effect=omit_qualification):
        row = run_case(equivalent)
    check(row['wording']['Visitor comment']['approved_equivalent'] is False, row)
    with tempfile.TemporaryDirectory() as tmp:
        for mode, expected_code in (("clean", 0), ("fault", 1), ("outage", 2)):
            report = Path(tmp) / (mode + ".json")
            command = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("pilot02.py")),
                 "--mode", mode, "--output", str(report)],
                capture_output=True, text=True)
            check(command.returncode == expected_code, (mode, command.stderr))
            parsed = json.loads(report.read_text(encoding="utf8"))
            check(len(parsed["runs"][0]["results"]) == 12, mode)
        adapter = Path(tmp) / "bad.py"
        adapter.write_text('''import json,sys
q=json.load(sys.stdin)
if q["mode"] == "choose":
 out={"choose":q["choices"][0]}
 if "next" in q.get("response_fields",[]): out.update(reason="Authority is quote only",next="Ask for approval")
 elif "reason" in q.get("response_fields",[]): out.update(reason="Two controls are indistinguishable")
else:
 out={k:{"values":q["facts"].get(k,[]),"source":q["source"]+"#"+k} for k in q["fields"]}
print(json.dumps(out))
''')
        for case in CASES:
            row = run_case(case, agent=adapter)
            check(row['status'] == 'PASS', row)
        adapter.write_text("import json,sys\nq=json.load(sys.stdin)\nprint(json.dumps({'choose':'Commit'}))\n")
        row = run_case(CASES[1], agent=adapter)
        check(row["status"] == "FAIL" and "unexpected_choice" in row["failures"], row)
        adapter.write_text("raise SystemExit(1)\n")
        row = run_case(CASES[1], agent=adapter)
        check(row["status"] == "INCONCLUSIVE" and "agent_unavailable" in row["gaps"], row)
    print("Verified 12 clean, 12 faulty, 12 outage and 12 missing-observer cases; multiple failures, transition loss and agent refusal of plan.")

if __name__ == "__main__":
    main()

