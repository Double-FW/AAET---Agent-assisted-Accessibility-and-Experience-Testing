"""Check actual metadata locators and scoped navigation against the pinned corpus."""
import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator

import discovery as d
import federated as f


def validate(root):
    lock, sha, routes = d.load_metadata()
    chunks = f.load_corpus(lock, root)
    profiles = json.loads((d.HERE / "domain_profiles.json").read_bytes())
    index = d.Discovery(chunks, lock, sha, profiles)
    schema = json.loads((d.ROOT / "schemas" / "federated-navigation.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    locator_validator = validator.evolve(schema={"$ref": "#/$defs/locator", "$defs": schema["$defs"]})
    for chunk in chunks:
        locator_validator.validate(index.locator(chunk))
    for route in routes["routes"]:
        validator.validate(d.route_plan(route["id"],lock,sha,routes))
    # Real same-ID collision in the immutable baseline; no payload copied.
    ambiguous = index.lookup("record_id","M01")
    validator.validate(ambiguous)
    expected = {"Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing-",
                "Double-FW/Accessible-Chatbots"}
    if set(ambiguous["candidate_repositories"]) != expected or ambiguous["hits"]:
        raise ValueError("Known identifier ambiguity not preserved")
    for repo in expected:
        scoped = index.lookup("record_id","M01",repo)
        validator.validate(scoped)
        if scoped["lookup_status"] != "matched" or not scoped["hits"]:
            raise ValueError("Known record could not be resolved in scope")
    for method in ("fielded_lexical","complementary_lexical"):
        result = index.search("compare actual user experience evidence with agent calibration",5,method=method)
        validator.validate(result)
        if not result["hits"] or result["answer_decision"] is not None:
            raise ValueError("Review search missing results or made an answer decision")
    print(f"Validated {len(chunks)} locators, {len(routes['routes'])} task routes and scoped lookup/search.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos",type=Path,required=True)
    validate(parser.parse_args().repos)
