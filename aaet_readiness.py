"""Check or regenerate an offline, review-only integration package fingerprint."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

import aaet
from aaet_definition_manifest import checked_definitions

ROOT = aaet.ROOT
INTEGRATION = ROOT / "integration"
RAG = ROOT / "RAG Server Documentation"
FED = RAG / "federated"
OPERATIONS = INTEGRATION / "operation_manifest.json"
PACKAGE = INTEGRATION / "readiness_manifest.json"
# Fixed operation inventory: a manifest edit alone cannot grant a new capability.
CONTRACTS = {
    "list_tests": ("catalogue_review", "integration-catalogue-list"),
    "get_test": ("catalogue_review", "integration-test-detail"),
    "draft_selection": ("catalogue_review", "selection-plan"),
    "route_task": ("federated_review", "federated-navigation"),
    "search_guidance": ("federated_review", "federated-navigation"),
    "lookup_record": ("federated_review", "federated-navigation"),
    "check_citations": ("federated_review", "integration-citation-check"),
    "inspect_report": ("calibration_review", "calibration-review"),
    "compare_calibration": ("calibration_review", "calibration-comparison"),
    "draft_retest": ("calibration_review", "calibration-retest-plan"),
    "review_assessment_record": ("private_assessment_review", "assessment-record-review"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def schema(name):
    return read(ROOT / "schemas" / (name + ".schema.json"))


def validate(name, value):
    require(Draft202012Validator(schema(name)).is_valid(value), "Invalid " + name)


def internal_refs(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "$ref":
                require(isinstance(child, str) and child.startswith("#/"), "External schema references are prohibited")
            else:
                internal_refs(child)
    elif isinstance(value, list):
        for child in value:
            internal_refs(child)


def operation_manifest():
    data = read(OPERATIONS)
    validate("integration-operation-manifest", data)
    records = data["operations"]
    require(len(records) == len(CONTRACTS) and {r["name"] for r in records} == CONTRACTS.keys(),
            "Operation manifest differs from supported review operations")
    for row in records:
        access, output = CONTRACTS[row["name"]]
        require(row["access_class"] == access and row["output_schema"] == "schemas/" + output + ".schema.json",
                "Operation access or output contract mismatch")
        input_schema = row["input_schema"]
        require(input_schema.get("type") == "object" and input_schema.get("additionalProperties") is False,
                "Operation input must reject undeclared fields")
        internal_refs(input_schema)
        Draft202012Validator.check_schema(input_schema)
        internal_refs(schema(output))
    return data


def federated_modules():
    # Import only code from the operator's trusted AAET checkout, never a remote repository.
    path = str(FED)
    if path not in sys.path:
        sys.path.insert(0, path)
    import discovery
    import federated
    require(Path(discovery.__file__).resolve() == FED / "discovery.py"
            and Path(federated.__file__).resolve() == FED / "federated.py", "Wrong federated modules")
    return discovery, federated


def asset_paths():
    # Digest metadata only. Original evaluator contents and answer values are not exported.
    paths = [
        "aaet.py", "aaet_registry.py", "aaet_selection.py", "aaet_requirements.py", "aaet_repository.py",
        "pilot03.py", "pilot03_cases.py", "pilot03_service.py", "verify_pilot03.py",
        "browser_assurance.py", "browser_assurance_fixture.py", "requirements-browser.txt",
        "integration/BROWSER_ASSURANCE.md", "tests/test_browser_assurance.py",
        ".github/workflows/browser-assurance.yml",
        "catalogue/requirements_mapping.json", "catalogue/pilot03_disposition.json",
        "catalogue/selection_profiles.json", "integration/PILOT_03.md", "tests/test_pilot03_and_requirements.py",
        "aaet_definition_manifest.py", "aaet_review.py", "aaet_integration.py", "aaet_readiness.py",
        "README.md", "guidance/Testing_and_Evidence.md", "guidance/Agent_Planning.md",
        "aaet_release.py", "release/version.json", "release/compatibility-baseline.json",
        "release/historical-baseline.json", "integration/RELEASE_HANDOFF.md",
        "release/CHANGELOG.md", "tests/test_release_handoff.py",
        ".github/workflows/rag-refresh.yml", ".github/workflows/rag-validate.yml",
        "requirements.txt", "requirements-dev.txt", "catalogue/test_registry.json",
        "catalogue/test_definition_manifest.json", "catalogue/proposal_relationships.json",
        "AGENTS.md", "AAET_Rule_Descriptions.md", "aaet_rule_descriptions.py",
        "catalogue/rule_descriptions_editorial.json", "tests/test_rule_descriptions.py",
        "integration/operation_manifest.json", "integration/README.md",
        "integration/TEST_DEFINITIONS_AND_SELECTION.md", "integration/TEST_MANAGEMENT.md",
        "integration/CROSS_REPOSITORY_RETRIEVAL.md", "integration/FINAL_READINESS.md",
        "integration/EVIDENCE_ASSURANCE.md",
        "tests/test_integration_readiness.py", "RAG Server Documentation/README.md",
        "RAG Server Documentation/source_selection.json", "RAG Server Documentation/Source_Inventory.json",
        "RAG Server Documentation/chunk_manifest.json", "RAG Server Documentation/chunks.jsonl",
        "RAG Server Documentation/RAG_Ingestion_Specification.md",
        "RAG Server Documentation/RAG_Deployment_Guide.md", "RAG Server Documentation/Task_Prompts.md",
        "RAG Server Documentation/task_routing.json", "RAG Server Documentation/build_reference.py",
        "RAG Server Documentation/chunk_sources.py", "RAG Server Documentation/tests/test_rag.py",
        "RAG Server Documentation/federated/corpus_lock.json",
        "RAG Server Documentation/federated/task_routes.json", "RAG Server Documentation/federated/domain_profiles.json",
        "RAG Server Documentation/federated/federated.py", "RAG Server Documentation/federated/discovery.py",
        "RAG Server Documentation/federated/complementary.py",
        "RAG Server Documentation/federated/multistage.py",
        "RAG Server Documentation/federated/evidence_assurance.py",
        "RAG Server Documentation/federated/evaluate_multistage.py",
        "RAG Server Documentation/federated/validate_assurance.py",
        "RAG Server Documentation/federated/multistage_results.json",
        "RAG Server Documentation/federated/Multistage_Results.md",
        "RAG Server Documentation/federated/latent_trial.py",
        "RAG Server Documentation/federated/latent_development_results.json",
        "RAG Server Documentation/federated/requirements-latent.txt",
        "RAG Server Documentation/federated/tests/test_multistage_assurance.py",
        "RAG Server Documentation/federated/tests/test_discovery.py",
        "RAG Server Documentation/federated/tests/test_federated.py",
        "RAG Server Documentation/federated/README.md", "RAG Server Documentation/federated/validate_integration.py",
        "RAG Server Documentation/federated/document_trial.py", "RAG Server Documentation/federated/document_trial_results.json",
        "RAG Server Documentation/federated/complementary_results.json", "RAG Server Documentation/federated/complementary_floors.json",
        "RAG Server Documentation/federated/floors.json", "RAG Server Documentation/federated/results.json",
        "RAG Server Documentation/federated/development.json", "RAG Server Documentation/federated/challenge.json",
        "RAG Server Documentation/eval_retrieval.py", "RAG Server Documentation/eval_v2.py",
        ".github/workflows/aaet-validate.yml", ".github/workflows/federated-rag-validate.yml",
    ]
    paths.extend(str(p.relative_to(ROOT)) for p in sorted((ROOT / "schemas").glob("*.schema.json")))
    return sorted(paths)


def rewrite_definition_refs(value):
    if isinstance(value, dict):
        return {k: ("#/$defs/definition_" + child.rsplit("/", 1)[1]
                    if k == "$ref" else rewrite_definition_refs(child)) for k, child in value.items()}
    if isinstance(value, list):
        return [rewrite_definition_refs(child) for child in value]
    return value


def schema_alignment():
    for p in sorted((ROOT / "schemas").glob("*.schema.json")):
        data = read(p)
        Draft202012Validator.check_schema(data)
        internal_refs(data)
    registry = schema("test-registry")["$defs"]
    definitions = schema("test-definition-manifest")["$defs"]
    expected = dict(registry, **{"definition_" + k: rewrite_definition_refs(v) for k, v in definitions.items()})
    require(schema("integration-catalogue-list")["$defs"] == registry
            and schema("integration-test-detail")["$defs"] == expected
            and schema("integration-citation-check")["$defs"] == schema("federated-navigation")["$defs"],
            "Integration metadata schemas differ from their canonical contracts")


def build():
    registry = aaet.checked_registry()
    definitions = checked_definitions()
    validate("test-registry", registry)
    validate("test-definition-manifest", definitions)
    operations = operation_manifest()
    schema_alignment()
    discovery, _ = federated_modules()
    lock, _, routes = discovery.load_metadata()
    fingerprints = {}
    for path in asset_paths():
        p = ROOT / path
        require(p.is_file() and p.resolve() == p, "Missing or indirect package asset")
        fingerprints[path] = digest(p)
    value = {"schema_version": "1.0.0", "scope": "repository_readiness_only", "server_implemented": False,
             "review_only": True, "repository": registry["repository"],
             "counts": {"executable": len(definitions["definitions"]),
                        "proposal_only": sum(not row["executable"] for row in registry["records"]),
                        "federated_repositories": len(lock["repositories"]),
                        "task_routes": len(routes["routes"]),
                        "review_operations": len(operations["operations"])},
             "files": fingerprints}
    validate("integration-readiness-manifest", value)
    return value


def serialise():
    return json.dumps(build(), indent=2, ensure_ascii=False) + "\n"


def checked_package():
    # Local integrity, not authenticity; the trusted operator pins the checkout.
    expected = serialise()
    require(PACKAGE.read_text(encoding="utf-8") == expected,
            "Readiness manifest stale; review the changes and regenerate")
    return json.loads(expected), hashlib.sha256(expected.encode("utf-8")).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.write:
        PACKAGE.write_text(serialise(), encoding="utf-8")
        print("Wrote package fingerprint; no deployment or approval.")
    else:
        data, sha = checked_package()
        print(f"Checked {len(data['files'])} pinned local assets; {data['counts']['review_operations']} read-only review operations.")
        print(f"Package SHA-256: {sha}; repository readiness only, not a server or release decision.")


if __name__ == "__main__":
    main()
