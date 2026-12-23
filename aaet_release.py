"""Build/check metadata-only audience profiles and a versioned review handoff.

The exporter never copies contents, fixture answers, raw observations or private
records. The profiles are a review plan, not a permission or packaging service.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator
from aaet_repository import current_repository

ROOT = Path(__file__).resolve().parent
RELEASE = ROOT / "release"
RAG = ROOT / "RAG Server Documentation"
VERSION_FILE = RELEASE / "version.json"
BASELINE = RELEASE / "compatibility-baseline.json"
HISTORICAL_BASELINE = RELEASE / "historical-baseline.json"
MANIFEST = RELEASE / "manifest.json"
PROFILE_NAMES = ("rag-review", "agent-assistance", "test-manager", "evaluator")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)-review\.([1-9][0-9]*)$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
SOURCE_IDS = {
    "AAET_User_Evidence_Guide.md": "AAET-S001",
    "guidance/Testing_and_Evidence.md": "AAET-G001",
    "guidance/Agent_Planning.md": "AAET-G002",
}
REVIEW_GUIDANCE = ("AAET_User_Evidence_Guide.md", "guidance/Testing_and_Evidence.md")
DECLARED_STATUS = {
    "AAET_User_Evidence_Guide.md": "unknown",
    "guidance/Testing_and_Evidence.md": "review guidance for the pilot programme",
    "guidance/Agent_Planning.md": "review guidance",
}
MANAGER_METADATA = (
    "catalogue/test_registry.json", "catalogue/test_definition_manifest.json",
    "catalogue/selection_profiles.json", "catalogue/proposal_relationships.json",
    "catalogue/pilot03_disposition.json", "catalogue/requirements_mapping.json",
    "integration/operation_manifest.json",
)
MANAGER_GUIDANCE = (
    "integration/README.md", "integration/TEST_DEFINITIONS_AND_SELECTION.md",
    "integration/TEST_MANAGEMENT.md", "integration/CROSS_REPOSITORY_RETRIEVAL.md",
    "integration/FINAL_READINESS.md", "integration/EVIDENCE_ASSURANCE.md",
    "integration/PILOT_03.md", "integration/BROWSER_ASSURANCE.md",
    "integration/RELEASE_HANDOFF.md",
)
# Explicit rather than directory/glob ingestion. The evaluator profile is not
# a publication or copy command; these existing trusted dependencies must not
# be sent to an assessed model.
EVALUATOR_ONLY = (
    "contract.json", "pilot02_cases.py", "pilot03_cases.py", "pilot03_service.py",
    "assess.py", "drivers.py", "quay.py", "pilot02.py", "pilot03.py",
    "aaet.py", "aaet_selection.py", "aaet_registry.py", "aaet_definition_manifest.py", "aaet_repository.py",
    "aaet_requirements.py", "aaet_review.py", "aaet_integration.py", "site_driver.py",
    "model_bridge.py", "MODEL_PROMPT.txt", "verify.py", "verify_pilot02.py",
    "verify_pilot03.py", "bridges_check.py", "browser_assurance.py",
    "browser_assurance_fixture.py", "catalogue.py", "examples/target.json",
    "examples/fault.json", "AAET_Test_Catalogue.md", "PILOT_02.md", "ADAPTERS.md",
    "proposals/pilot-0.2-test-design.md", "proposals/pilot-0.3-test-design.md",
    "requirements.txt", "requirements-dev.txt", "requirements-browser.txt",
)
HISTORICAL_LOCAL = (
    "source_selection.json", "Source_Inventory.json", "chunks.jsonl",
    "chunk_manifest.json", "task_routing.json",
)
PURPOSES = {
    "rag-review": ("authorised_guidance_reviewer", "current_guidance_source_candidates"),
    "agent-assistance": ("authorised_assisting_agent", "planning_guidance_only"),
    "test-manager": ("authorised_test_manager", "routing_and_read_only_review"),
    "evaluator": ("trusted_isolated_evaluator", "local_controlled_evaluation"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def serialise(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def encoded(data):
    return serialise(data).encode("utf-8")


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def safe_path(path):
    require(isinstance(path, str) and path and not path.startswith("/") and
            "\\" not in path and all(p not in ("", ".", "..") for p in path.split("/")),
            "Invalid asset path")
    full = ROOT / path
    require(full.resolve() == full and full.is_file(), "Missing or indirect asset: " + path)
    return full


def file_digest(path):
    return digest_bytes(safe_path(path).read_bytes())


def schema(name):
    return read(ROOT / "schemas" / (name + ".schema.json"))


def validate(name, payload):
    contract = schema(name)
    Draft202012Validator.check_schema(contract)
    require(Draft202012Validator(contract).is_valid(payload), "Invalid " + name)


def parse_version(value):
    m = VERSION_RE.fullmatch(value) if isinstance(value, str) else None
    require(m is not None, "Expected explicit package review prerelease version")
    return tuple(map(int, m.groups()))


def configuration():
    config = read(VERSION_FILE)
    require(set(config) == {"package_version", "status", "previous_baseline",
                           "historical_expected_drift", "historical_drift_reason"},
            "Invalid release configuration")
    parse_version(config["package_version"])
    require(config["status"] == "review_candidate" and SHA_RE.fullmatch(config["previous_baseline"]),
            "Invalid review release baseline")
    require(config["historical_expected_drift"] == ["README.md"] and
            isinstance(config["historical_drift_reason"], str) and bool(config["historical_drift_reason"]),
            "Historical divergence requires separate reviewed policy change")
    return config


def row(path, kind):
    item = {"path": path, "sha256": file_digest(path), "asset_class": kind}
    if kind == "canonical_guidance":
        item.update(source_id=SOURCE_IDS[path], selection_role="review_only",
                    authority="pilot_guidance_not_assessment_evidence",
                    declared_source_status=DECLARED_STATUS[path])
    return item


def profile_contract_paths():
    schemas = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "schemas").glob("*.schema.json"))
    tests = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "tests").glob("test_*.py"))
    return schemas, tests


def profiles(config):
    schemas, tests = profile_contract_paths()
    manager = [row(p, "review_metadata") for p in MANAGER_METADATA] + [
        row(p, "operational_guidance") for p in MANAGER_GUIDANCE] + [
        row(p, "review_contract") for p in schemas]
    contents = {
        "rag-review": [row(p, "canonical_guidance") for p in REVIEW_GUIDANCE],
        "agent-assistance": [row(p, "canonical_guidance") for p in SOURCE_IDS],
        "test-manager": manager,
        "evaluator": [row(p, "evaluator_only") for p in EVALUATOR_ONLY + tuple(tests)] +
                     [row(p, "review_metadata") for p in MANAGER_METADATA] +
                     [row(p, "review_contract") for p in schemas],
    }
    result = {}
    for name, assets in contents.items():
        audience, purpose = PURPOSES[name]
        value = {"schema_version": "1.0.0", "package_version": config["package_version"],
                 "profile": name, "audience": audience, "purpose": purpose,
                 "revision_binding": "consumer_must_pin_trusted_git_revision",
                 "default_retrieval": False, "production_approved": False,
                 "assessment_model_allowed": False,
                 "ingestion_candidates": name == "rag-review",
                 "assets": sorted(assets, key=lambda a: a["path"])}
        validate("release-profile", value)
        require(len({a["path"] for a in assets}) == len(assets), "Duplicate profile asset")
        result[name] = value
    check_separation(result)
    return result


def check_separation(values):
    require(set(values) == set(PROFILE_NAMES), "Profile inventory differs")
    schemas, tests = profile_contract_paths()
    metadata_classes = {p: "review_metadata" for p in MANAGER_METADATA}
    contract_classes = {p: "review_contract" for p in schemas}
    expected_assets = {
        "rag-review": {p: "canonical_guidance" for p in REVIEW_GUIDANCE},
        "agent-assistance": {p: "canonical_guidance" for p in SOURCE_IDS},
        "test-manager": metadata_classes | contract_classes |
                       {p: "operational_guidance" for p in MANAGER_GUIDANCE},
        "evaluator": metadata_classes | contract_classes |
                     {p: "evaluator_only" for p in EVALUATOR_ONLY + tuple(tests)},
    }
    for name, profile in values.items():
        validate("release-profile", profile)
        require(profile["profile"] == name and
                (profile["audience"], profile["purpose"]) == PURPOSES[name] and
                profile["ingestion_candidates"] == (name == "rag-review"),
                "Profile purpose differs")
        assets = profile["assets"]
        require(len({a["path"] for a in assets}) == len(assets), "Duplicate profile asset")
        require({a["path"]: a["asset_class"] for a in assets} == expected_assets[name],
                "Profile asset selection or classification differs")
        for asset in assets:
            path, kind = asset["path"], asset["asset_class"]
            require(asset["sha256"] == file_digest(path), "Profile fingerprint differs: " + path)
            if kind == "canonical_guidance":
                require(path in SOURCE_IDS and asset.get("source_id") == SOURCE_IDS[path] and
                        asset.get("selection_role") == "review_only" and
                        asset.get("authority") == "pilot_guidance_not_assessment_evidence" and
                        asset.get("declared_source_status") == DECLARED_STATUS[path],
                        "Unknown or unqualified canonical guidance source")
            else:
                require(not set(asset) & {"source_id", "selection_role", "authority", "declared_source_status"},
                        "Operational asset cannot be a source")
            if name in ("rag-review", "agent-assistance"):
                require(kind == "canonical_guidance" and
                        path in (REVIEW_GUIDANCE if name == "rag-review" else SOURCE_IDS),
                        "Non-guidance asset in assistance or retrieval profile")
            if path in EVALUATOR_ONLY or path.startswith(("tests/", "examples/")):
                require(name == "evaluator" and kind == "evaluator_only",
                        "Evaluator-only asset outside evaluator profile")
            if kind == "evaluator_only":
                require(name == "evaluator", "Evaluator material in a review profile")
            require(not path.startswith("RAG Server Documentation/"),
                    "Historical benchmark is never a current distribution source")
    for name, expected in (("rag-review", set(REVIEW_GUIDANCE)),
                           ("agent-assistance", set(SOURCE_IDS))):
        require({a["path"] for a in values[name]["assets"]} == expected,
                "Missing or unexpected current guidance source")


def compatibility():
    prior = read(BASELINE)
    require(prior["scope"] == "byte_identical_existing_contracts" and
            SHA_RE.fullmatch(prior["baseline_revision"]) and len(prior["files"]) == 20,
            "Invalid prior contract baseline")
    for path, expected in prior["files"].items():
        require(file_digest(path) == expected, "Existing contract changed; migration review required: " + path)
    return {"baseline_revision": prior["baseline_revision"],
            "unchanged_existing_contracts": len(prior["files"]),
            "baseline_sha256": file_digest("release/compatibility-baseline.json")}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], stderr=subprocess.PIPE).decode().strip()


def historical(config):
    inventory = read(RAG / "Source_Inventory.json")
    pin = inventory["source_revision"]
    baseline = read(HISTORICAL_BASELINE)
    require(baseline["scope"] == "frozen_local_and_federated_benchmark_generation" and
            baseline["source_revision"] == pin and
            set(baseline["files"]) == {"RAG Server Documentation/" + p for p in
                                      HISTORICAL_LOCAL + ("federated/corpus_lock.json",)},
            "Invalid historical benchmark baseline")
    for path, expected in baseline["files"].items():
        require(file_digest(path) == expected, "Historical benchmark changed; create a separate version: " + path)
    require(SHA_RE.fullmatch(pin), "Invalid historical source revision")
    try:
        git("merge-base", "--is-ancestor", pin, "HEAD")
    except subprocess.CalledProcessError as exc:
        raise ValueError("Historical source pin must be an ancestor in a full clone") from exc
    changed = []
    pinned = {r["path"]: r["git_blob"] for r in inventory["sources"]}
    pinned.update(inventory["dependency_blobs"])
    pinned["LICENSE"] = inventory["repository_licence_blob"]
    for path, blob in pinned.items():
        require(git("rev-parse", pin + ":" + path) == blob, "Historical source blob differs")
        safe_path(path)
        if git("hash-object", "--", path) != blob:
            changed.append(path)
    require(sorted(changed) == config["historical_expected_drift"],
            "Unexpected historical source drift; review before updating the policy")
    lock = read(RAG / "federated/corpus_lock.json")
    require(len(lock["repositories"]) == 20, "Federated lock inventory differs")
    return {"scope": "frozen_evaluator_benchmark_not_current_retrieval",
            "source_revision": pin, "source_count": len(inventory["sources"]),
            "expected_current_drift": sorted(changed),
            "files": {p: file_digest("RAG Server Documentation/" + p) for p in HISTORICAL_LOCAL},
            "federated_lock_sha256": file_digest("RAG Server Documentation/federated/corpus_lock.json"),
            "federated_repository_count": len(lock["repositories"])}


def build():
    config = configuration()
    values = profiles(config)
    registry = read(ROOT / "catalogue/test_registry.json")
    # Check the covered infrastructure rather than trusting a stale digest.
    from aaet_readiness import checked_package
    readiness, _ = checked_package()
    ops = read(ROOT / "integration/operation_manifest.json")
    definitions = read(ROOT / "catalogue/test_definition_manifest.json")
    executable = sum(r["executable"] for r in registry["records"])
    candidate = len(registry["records"]) - executable
    require(executable == len(definitions["definitions"]), "Definition and registry count mismatch")
    manifest = {
        "schema_version": "1.0.0", "package_version": config["package_version"],
        "status": "review_candidate", "server_implemented": False, "production_approved": False,
        "assessment_model_allowed": False, "revision_binding": "consumer_must_pin_trusted_git_revision",
        "version_config_sha256": file_digest("release/version.json"),
        "readiness_sha256": file_digest("integration/readiness_manifest.json"),
        "compatibility": compatibility(), "historical_benchmarks": historical(config),
        "profiles": {name: {"path": f"release/{name}.json", "sha256": digest_bytes(encoded(value)),
                            "asset_count": len(value["assets"])} for name, value in values.items()},
        "counts": {"catalogue_records": len(registry["records"]), "executable": executable,
                   "proposal_only": candidate, "operations": len(ops["operations"]),
                   "current_review_sources": len(values["rag-review"]["assets"]),
                   "readiness_assets": len(readiness["files"])},
    }
    validate("release-manifest", manifest)
    return {RELEASE / (name + ".json"): val for name, val in values.items()} | {MANIFEST: manifest}


def check_version_against(base, current):
    """A changed release must use a strictly later package review version.

    Previous existing contract/baseline bytes are separately protected. First
    release is allowed when the trusted base predates the manifest.
    """
    git("rev-parse", "--verify", base + "^{commit}")
    paths = git("ls-tree", "--name-only", base + ":release") if git(
        "ls-tree", "--name-only", base, "release") == "release" else ""
    if "manifest.json" not in paths.splitlines():
        return
    old = json.loads(git("show", base + ":release/manifest.json"))
    if old != current:
        require(parse_version(current["package_version"]) > parse_version(old["package_version"]),
                "Release contents changed without a later package version")
    for filename in ("compatibility-baseline.json", "historical-baseline.json"):
        old_baseline = json.loads(git("show", base + ":release/" + filename))
        require(old_baseline == read(RELEASE / filename),
                "Existing frozen baseline changed; separate migration required: " + filename)


def upstream_rows(lock, run=subprocess.run):
    """Read-only default-HEAD monitor, never updates locks, clones or sources."""
    names = [r["repository"] for r in lock["repositories"]]
    require(len(names) == len(set(names)) == 20, "Invalid federated repository inventory")
    result = []
    for row in lock["repositories"]:
        name, pin = row["repository"], row["export_revision"]
        require(row["visibility"] == "public" and re.fullmatch(r"Double-FW/[A-Za-z0-9_.-]+", name)
                and SHA_RE.fullmatch(pin), "Invalid public lock entry")
        state = "unavailable"
        try:
            response = run(["git", "ls-remote", "--exit-code", "https://github.com/" + current_repository(name) + ".git", "HEAD"],
                           timeout=15, check=True, capture_output=True, text=True,
                           env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
            fields = response.stdout.strip().split()
            if len(fields) == 2 and SHA_RE.fullmatch(fields[0]) and fields[1] == "HEAD":
                state = "same_head" if fields[0] == pin else "different_head_review_needed"
        except (subprocess.SubprocessError, OSError):
            pass
        result.append({"repository": name, "state": state})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    p.add_argument("--base", help="Trusted Git base commit for package version regression check")
    p.add_argument("--upstream", action="store_true", help="Read-only public upstream HEAD monitor")
    args = p.parse_args()
    if args.write and (args.base or args.upstream):
        p.error("Use --base and --upstream only with --check")
    try:
        outputs = build()
        if args.write:
            for path, data in outputs.items():
                path.write_bytes(encoded(data))
            print("Wrote four metadata profiles and versioned review release candidate.")
        else:
            for path, data in outputs.items():
                require(path.read_bytes() == encoded(data), "Stale release asset: " + str(path.relative_to(ROOT)))
            if args.base:
                check_version_against(args.base, outputs[MANIFEST])
            print("Verified four separated profiles, current source hashes, prior contract compatibility and historical drift.")
        if args.upstream:
            rows = upstream_rows(read(RAG / "federated/corpus_lock.json"))
            for row in rows:
                print(row["repository"] + ": " + row["state"])
            if any(row["state"] == "unavailable" for row in rows):
                raise SystemExit(2)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
