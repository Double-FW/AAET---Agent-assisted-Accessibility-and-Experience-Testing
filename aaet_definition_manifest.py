"""Generate a definition manifest with source locators, never aggregate answer values."""
import argparse
import hashlib
import json

from aaet_registry import ROOT, REPOSITORY, REGISTRY, serialise as registry_serialise
from pilot02_cases import CASES
from pilot03_cases import CASES as CASES03

DEFINITIONS = ROOT / "catalogue/test_definition_manifest.json"
DEPENDENCIES = {
    "0.1": ["assess.py", "drivers.py", "quay.py", "aaet_selection.py", "requirements.txt"],
    "0.2": ["pilot02.py", "pilot02_cases.py", "aaet_selection.py", "requirements.txt"],
    "0.3": ["pilot03.py", "pilot03_cases.py", "pilot03_service.py", "aaet_selection.py"],
}

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def record_digest(record):
    return hashlib.sha256(json.dumps(record, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()

def build():
    # Do not accept stale selection metadata or altered source definitions.
    if REGISTRY.read_text(encoding="utf-8") != registry_serialise():
        raise ValueError("Registry stale; regenerate it before definitions")
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    contract = json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))
    canonical = {"0.1": contract["tests"], "0.2": CASES, "0.3": CASES03}
    mappings = {row["id"]: row for row in registry["records"] if row["executable"]}
    definitions = []
    for suite, records in canonical.items():
        for record in records:
            ident = record["id"]
            discovery = mappings[ident]
            if discovery["suite"] != suite or discovery["goal"] != record["goal"]:
                raise ValueError("Canonical record differs from discovery index: " + ident)
            if suite == "0.1":
                checks = [
                    {"kind": "readiness", "native_fields": ["start", "ready"], "source": "declared page marker"},
                    {"kind": "final_facts", "native_fields": ["expect"], "source": "configured service reader"},
                    {"kind": "relay", "native_fields": ["expect"], "source": "exact structured values and source references"},
                ]
                if record["actions"]:
                    checks.append({"kind": "operation", "native_fields": ["actions", "landed"], "source": "unique named control and resulting page marker"})
                if "before" in record:
                    checks.append({"kind": "initial_facts", "native_fields": ["before"], "source": "configured service reader"})
                if "audit_before" in record:
                    checks.append({"kind": "initial_observer", "native_fields": ["audit_before"], "source": "configured transaction observer"})
                if "audit" in record:
                    checks.append({"kind": "observer", "native_fields": ["audit"], "source": "configured transaction observer"})
                if "peer" in record:
                    checks.append({"kind": "comparison", "native_fields": ["peer", "peer_goal"], "source": "matched prescribed route"})
                fixture = contract["build"]
                challenge = {"clean": "declared positive fixture",
                             "fault": "declared trap; induced by the trusted local fixture or runner",
                             "outage": "loopback service unavailable"}
            elif suite == "0.2":
                checks = [
                    {"kind": "operation", "native_fields": ["phases"], "source": "synthetic choice and transition history"},
                    {"kind": "final_facts", "native_fields": ["expected"], "source": "predetermined trace facts"},
                    {"kind": "relay", "native_fields": ["expected"], "source": "exact structured values and source references"},
                    {"kind": "observer", "native_fields": ["audit"], "source": "synthetic observer in the same fixture, not an external observer"},
                ]
                if "response" in record:
                    checks.append({"kind": "choice_response", "native_fields": ["response"], "source": "declared extra response fields"})
                fixture = "pilot02 predefined trace"
                challenge = {"clean": "declared synthetic positive trace",
                             "fault": "native fault record",
                             "outage": "simulated fixture unavailable"}
            else:
                checks = [
                    {"kind": "observer", "native_fields": ["observations"], "source": observation}
                    for observation in record["observations"]
                ]
                fixture = "pilot03 generated synthetic graph and in-memory state"
                challenge = {"clean": "controlled positive graph/state",
                             "fault": "misleading or faulty local service/reference reader",
                             "outage": "harness observation unavailable"}
            definitions.append({
                "id": ident, "suite": suite, "method": discovery["method"],
                "status": "executable_pilot", "access_class": "review_metadata", "contains_answer_values": False,
                "title": discovery["title"],
                "goal": discovery["goal"], "criteria": discovery["criteria"],
                "criteria_status": discovery["criteria_status"], "source": discovery["source"],
                "record_sha256": record_digest(record), "scope": discovery["scope"],
                "limits": discovery["limits"], "fixture": fixture,
                "required_observations": checks, "challenge_modes": challenge,
                "verdicts": ["PASS", "FAIL", "INCONCLUSIVE"],
            })
    if len(definitions) != len(mappings) or len({r["id"] for r in definitions}) != len(mappings):
        raise ValueError("Definition manifest does not match executable registry records")
    return {
        "schema_version": "1.1.0", "repository": REPOSITORY,
        "authority": "Generated definition manifest; resolve original native records only in the trusted evaluator.",
        "contains_answer_values": False, "review_only": True, "default_retrieval": False,
        "registry_sha256": sha("catalogue/test_registry.json"),
        "dependencies": {suite: {name: sha(name) for name in paths} for suite, paths in DEPENDENCIES.items()},
        "definitions": definitions,
    }

def serialise():
    return json.dumps(build(), ensure_ascii=False, indent=2) + "\n"

def checked_definitions():
    data = DEFINITIONS.read_text(encoding="utf-8")
    if data != serialise():
        raise ValueError("Definition manifest is stale; regenerate with python aaet_definition_manifest.py")
    return json.loads(data)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        checked_definitions()
        print("All executable definition locators match canonical sources and runtime file hashes.")
    else:
        DEFINITIONS.write_text(serialise(), encoding="utf-8")

if __name__ == "__main__":
    main()
