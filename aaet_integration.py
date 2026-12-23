"""Local transport-neutral AAET review reference; no server, SDK or execution tool.

The hosting operator, not a request or model, supplies the trusted review context.
Do not expose this module, checkout, raw corpus or evaluator to the assessment model.
"""
import copy
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

from jsonschema import Draft202012Validator

import aaet
from aaet_repository import locked_repository, locked_scope
from aaet_definition_manifest import checked_definitions
from aaet_selection import discover, plan
import aaet_review as review
import aaet_readiness as readiness

VERSION = "1.0.0"
MAX_REQUEST_BYTES = 32 * 1024
MAX_RESPONSE_BYTES = 512 * 1024
ACCESS_CLASSES = frozenset(access for access, _ in readiness.CONTRACTS.values())
OPAQUE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


class Refusal(Exception):
    """A stable public error code; never includes exception text or request content."""
    def __init__(self, code):
        self.code = code


def require(condition, code):
    if not condition:
        raise Refusal(code)


def error(code):
    return {"contract_version": VERSION, "status": "error", "code": code}


def parse_json(raw, maximum):
    require(type(raw) is bytes and len(raw) <= maximum, "invalid_request")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=review.unique_object,
                          parse_constant=review.invalid_constant)
    except (ValueError, UnicodeError, RecursionError, OverflowError):
        raise Refusal("invalid_request") from None


@dataclass(frozen=True)
class RecordGrant:
    """Already authorised object bytes and digest supplied by the trusted operator.

    The digest binds bytes to the grant, but does not authenticate their origin.
    """
    kind: str  # "calibration" or "assessment"
    content: bytes
    sha256: str


class ReviewSession:
    """One read-only review context and verified immutable package.

    This is an in-process reference interface, not authentication, a sandbox,
    an MCP dispatcher, or a client-facing file resolver. All constructor
    parameters are operator-only; client input is the invoke() byte envelope.
    """
    def __init__(self, *, audience="unclassified", capabilities=(), records=None,
                 federated_root=None, allowed_repositories=()):
        self.audience = audience
        self.capabilities = frozenset(capabilities)
        if not self.capabilities <= ACCESS_CLASSES:
            raise ValueError("Unknown trusted capability")
        self.records = dict(records or {})
        if any(not isinstance(k, str) or not OPAQUE_ID.fullmatch(k) or not isinstance(v, RecordGrant)
               for k, v in self.records.items()):
            raise ValueError("Invalid operator-supplied record grants")
        self.root = Path(federated_root) if federated_root is not None else None
        self.allowed = frozenset(locked_scope(allowed_repositories))
        self.package = None
        self.index = None
        self.registry = None
        self.definitions = None
        self.federated_metadata = None

    def initialise(self):
        if self.package is not None:
            return
        try:
            package, sha = readiness.checked_package()
            registry, definitions = aaet.checked_registry(), checked_definitions()
            descriptors = {r["name"]: r for r in readiness.operation_manifest()["operations"]}
        except (ValueError, OSError, KeyError, TypeError, ImportError):
            raise Refusal("integrity_error") from None
        self.package, self.package_sha = package, sha
        self.registry, self.definitions, self.descriptors = registry, definitions, descriptors

    def federated(self, *, need_index):
        if self.federated_metadata is None:
            try:
                d, f = readiness.federated_modules()
                lock, sha, routes = d.load_metadata()
                universe = {r["repository"] for r in lock["repositories"]}
                require(bool(self.allowed) and self.allowed <= universe, "scope_unavailable")
                self.federated_metadata = d, f, lock, sha, routes
            except (ValueError, OSError, KeyError, TypeError, ImportError):
                raise Refusal("integrity_error") from None
        d, f, lock, sha, routes = self.federated_metadata
        if need_index and self.index is None:
            require(self.root is not None, "scope_unavailable")
            try:
                # Verify the original full lock first. Only the permitted subset is
                # used to construct this session's isolated retrieval index.
                verified = f.load_corpus(lock, self.root)
                sublock = dict(lock, repositories=[r for r in lock["repositories"]
                                                  if r["repository"] in self.allowed])
                profiles = readiness.read(readiness.FED / "domain_profiles.json")
                self.index = d.Discovery([c for c in verified if c["source_repository"] in self.allowed],
                                         sublock, sha, {r: profiles[r] for r in self.allowed})
            except (OSError, ValueError, KeyError, TypeError, f.subprocess.SubprocessError):
                raise Refusal("scope_unavailable") from None
        return d, lock, sha, routes

    def approved_record(self, ident, kind):
        grant = self.records.get(ident)
        # Unknown, ungranted, and wrong record type intentionally indistinguishable.
        require(grant is not None and grant.kind == kind, "not_found_or_not_authorised")
        require(type(grant.content) is bytes and len(grant.content) <= review.MAX_BYTES
                and isinstance(grant.sha256, str)
                and hashlib.sha256(grant.content).hexdigest() == grant.sha256, "invalid_record")
        try:
            return parse_json(grant.content, review.MAX_BYTES), grant.sha256
        except Refusal:
            raise Refusal("invalid_record") from None

    def inspected_report(self, ident):
        record, sha = self.approved_record(ident, "calibration")
        try:
            return review.inspect(record, sha)
        except (ValueError, TypeError, KeyError, AttributeError, IndexError):
            raise Refusal("invalid_record") from None

    def invoke(self, raw):
        """Validate a bounded UTF-8 JSON request; return a versioned response object.

        No raw native reports or source excerpts are returned. Successful operation
        status means the review call worked, never a test or conformance pass.
        """
        try:
            require(self.audience == "authorised_reviewer", "not_authorised")
            request = parse_json(raw, MAX_REQUEST_BYTES)
            require(Draft202012Validator(readiness.schema("integration-request")).is_valid(request),
                    "invalid_request")
            operation, args = request["operation"], request["arguments"]
            require(operation in readiness.CONTRACTS, "invalid_request")
            access, result_schema = readiness.CONTRACTS[operation]
            require(access in self.capabilities, "not_authorised")
            self.initialise()
            require(Draft202012Validator(self.descriptors[operation]["input_schema"]).is_valid(args),
                    "invalid_request")
            # JSON Schema accepts 1.0 as integer. Keep the reference boundary exact.
            for key in ("limit", "offset"):
                require(key not in args or type(args[key]) is int, "invalid_request")
            result = self.perform(operation, args)
            try:
                review.validate_schema(result_schema, result)
            except (ValueError, OSError, TypeError):
                raise Refusal("integrity_error") from None
            response = {"contract_version": VERSION, "status": "ok", "operation": operation,
                        "access_class": access, "package_manifest_sha256": self.package_sha, "result": result}
            require(len(json.dumps(response, ensure_ascii=False, allow_nan=False).encode("utf-8"))
                    <= MAX_RESPONSE_BYTES, "operation_failed")
            readiness.validate("integration-response", response)
            # No mutable session state is returned to the caller.
            return copy.deepcopy(response)
        except Refusal as exc:
            return error(exc.code)
        except Exception:
            # No path, raw value, stack trace or private record is exposed at the boundary.
            # A real operator should log minimal classified diagnostics separately.
            return error("operation_failed")

    def perform(self, operation, args):
        hashes = self.package["files"]
        if operation in ("list_tests", "draft_selection"):
            filters = dict(args)
            offset, limit = filters.pop("offset", 0), filters.pop("limit", 20)
            try:
                if operation == "draft_selection":
                    result = plan(self.registry, **filters)
                    # Preserve that a literal query was supplied without echoing it.
                    query = result["filters"].pop("query", None)
                    result["filters"]["query_supplied"] = query is not None
                    return result
                rows = discover(self.registry, **filters)
            except ValueError:
                raise Refusal("invalid_request") from None
            return {"scope": "catalogue_review_only", "status": "matched" if rows else "no_match_not_coverage",
                    "total_matches": len(rows), "offset": offset, "limit": limit,
                    "has_more": offset + limit < len(rows), "records": rows[offset:offset + limit],
                    "registry_sha256": hashes["catalogue/test_registry.json"]}
        if operation == "get_test":
            rows = [r for r in self.registry["records"] if r["id"] == args["id"]]
            require(len(rows) == 1, "not_found_or_not_authorised")
            definition = next((r for r in self.definitions["definitions"] if r["id"] == args["id"]), None)
            require((definition is not None) == rows[0]["executable"], "integrity_error")
            return {"scope": "catalogue_review_only", "record": rows[0], "definition": definition,
                    "registry_sha256": hashes["catalogue/test_registry.json"],
                    "definition_manifest_sha256": hashes["catalogue/test_definition_manifest.json"]}
        if operation == "route_task":
            d, lock, sha, routes = self.federated(need_index=False)
            try:
                output = d.route_plan(args["task"], lock, sha, routes)
            except ValueError:
                raise Refusal("not_found_or_not_authorised") from None
            for role in ("primary", "complementary"):
                output[role] = [r for r in output[role] if r["repository"] in self.allowed]
            require(bool(output["primary"]), "scope_unavailable")
            output["limits"].append("Route suggestions restricted to the operator-authorised domains.")
            return output
        if operation in ("search_guidance", "lookup_record", "check_citations"):
            # Validate explicit scope before loading anything or looking up records.
            requested = args.get("repositories")
            try:
                scoped = None if requested is None else locked_scope(requested)
            except ValueError:
                raise Refusal("invalid_request") from None
            require(scoped is None or set(scoped) <= self.allowed, "not_authorised")
            require("repository" not in args or locked_repository(args["repository"]) in self.allowed,
                    "not_authorised")
            if operation == "check_citations":
                require(all(locked_repository(c["repository"]) in self.allowed
                            for c in args["citations"]), "not_authorised")
            _, _, lock_sha, _ = self.federated(need_index=True)
            try:
                if operation == "search_guidance":
                    return self.index.search(args["query"], args.get("limit", 10), args.get("repositories"),
                                             args.get("method", "fielded_lexical"))
                if operation == "lookup_record":
                    return self.index.lookup(**args)
                citations = args["citations"]
                require(len({c["chunk_id"] for c in citations}) == len(citations), "invalid_request")
                locators = []
                for claim in citations:
                    row = self.index.by_id.get(claim["chunk_id"])
                    require(row is not None, "not_found_or_not_authorised")
                    actual = self.index.locator(row)
                    require(type(claim["line_start"]) is int and type(claim["line_end"]) is int
                            and all(actual[key] == value for key, value in claim.items()), "invalid_record")
                    locators.append(actual)
                return {"scope": "locator_integrity_only", "lock_sha256": lock_sha,
                        "verified_locator_count": len(locators), "locators": locators,
                        "evidence_sufficiency": "not_assessed", "answer_decision": None}
            except ValueError:
                raise Refusal("invalid_request") from None
        if operation == "inspect_report":
            return self.inspected_report(args["report_id"])
        if operation == "compare_calibration":
            return review.compare(self.inspected_report(args["baseline_report_id"]),
                                  self.inspected_report(args["current_report_id"]))
        if operation == "draft_retest":
            return review.retest_plan(self.inspected_report(args["report_id"]))
        if operation == "review_assessment_record":
            record, sha = self.approved_record(args["record_id"], "assessment")
            try:
                return review.review_management(record, sha)
            except (ValueError, TypeError, KeyError, AttributeError, IndexError):
                raise Refusal("invalid_record") from None
        raise Refusal("invalid_request")
