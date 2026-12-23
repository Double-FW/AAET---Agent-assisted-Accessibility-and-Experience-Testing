"""Read-only task routing, scoped lookup and retrieval locators for authorised review.

This is not a network service, answer generator or model-under-test interface.
The caller supplies a trusted local directory of the pinned public Git clones.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

import federated as f
from aaet_repository import current_repository, locked_repository, locked_scope
from complementary import ComplementaryLexical
from multistage import MultiStage
from eval_retrieval import tokens

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERSION = "1.0.0"
LIMITS = [
    "Public review snapshot only; current visibility, freshness and authority require independent review.",
    "A locator or domain relationship is not a result, coverage decision, approval or evidence of people’s experiences.",
    "Do not provide evaluator sources or answer keys to the model under assessment.",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_metadata():
    raw = (HERE / "corpus_lock.json").read_bytes()
    lock = json.loads(raw)
    f.validate_lock(lock)
    routes = json.loads((HERE / "task_routes.json").read_bytes())
    validate_routes(routes, lock)
    return lock, f.digest(raw), routes


def validate_routes(routes, lock):
    require(set(routes) == {"schema_version", "scope", "routes"}
            and routes["schema_version"] == VERSION and routes["scope"] == "review_navigation_only",
            "Invalid route contract")
    expected = {x["repository"] for x in lock["repositories"]}
    require(isinstance(routes["routes"], list) and bool(routes["routes"]), "Missing task routes")
    seen, covered = set(), set()
    for r in routes["routes"]:
        require(set(r) == {"id", "title", "primary", "complementary", "required_context", "limits", "local_workflow"}
                and isinstance(r["id"], str) and re.fullmatch(r"[a-z][a-z0-9_]{1,63}", r["id"])
                and r["id"] not in seen, "Invalid or duplicate route")
        seen.add(r["id"])
        require(all(isinstance(r[k], str) and r[k].strip() for k in ("title", "limits", "local_workflow")),
                "Missing task guidance")
        require(r["local_workflow"] in ("integration/TEST_DEFINITIONS_AND_SELECTION.md",
                                      "integration/TEST_MANAGEMENT.md", "AAET_User_Evidence_Guide.md")
                and (ROOT / r["local_workflow"]).is_file(), "Unrecognised local workflow")
        require(isinstance(r["required_context"], list) and bool(r["required_context"])
                and all(isinstance(x, str) and x.strip() for x in r["required_context"]), "Missing task context")
        require(isinstance(r["primary"], list) and bool(r["primary"])
                and isinstance(r["complementary"], list), "Invalid domain roles")
        names = set()
        for item in r["primary"] + r["complementary"]:
            require(set(item) == {"repository", "role"} and item["repository"] in expected
                    and item["repository"] not in names and isinstance(item["role"], str)
                    and bool(item["role"].strip()), "Unknown, duplicated or role-less domain")
            names.add(item["repository"])
        covered.update(names)
    require(covered == expected, "Some reviewed domains have no task route")


def base(lock_sha256, operation):
    return {"schema_version": VERSION, "scope": "review_navigation_only", "operation": operation,
            "lock_sha256": lock_sha256, "limits": LIMITS.copy()}


def route_plan(task, lock, lock_sha256, routes):
    """A human selects a task; the plan does not modify search permissions or ranks."""
    validate_routes(routes, lock)
    matches = [x for x in routes["routes"] if x["id"] == task]
    require(len(matches) == 1, "Unknown task route")
    route = matches[0]
    entries = {x["repository"]: x for x in lock["repositories"]}
    def project(rows):
        return [{**r, "source_revision": entries[r["repository"]]["source_revision"],
                 "export_revision": entries[r["repository"]]["export_revision"],
                 "package_path": entries[r["repository"]]["package_path"]} for r in rows]
    return {**base(lock_sha256, "route"), "task": route["id"], "title": route["title"],
            "primary": project(route["primary"]), "complementary": project(route["complementary"]),
            "required_context": route["required_context"], "task_limit": route["limits"],
            "local_workflow": route["local_workflow"],
            "route_status": "editorial_suggestions_not_coverage"}


class Discovery:
    def __init__(self, chunks, lock, lock_sha256, profiles):
        # Only instantiate from the fully verified pinned corpus (CLI: load_corpus).
        self.entries = {x["repository"]: x for x in lock["repositories"]}
        self.lock_sha256 = lock_sha256
        self.chunks = chunks
        self.by_id = {c["chunk_id"]: c for c in chunks}
        self.profiles = profiles
        # Cache only full-corpus engines within one verified snapshot instance.
        # Arbitrary restricted-scope combinations are not retained.
        self._global_engines = {}
        require(bool(chunks) and len(self.by_id) == len(chunks)
                and {c["source_repository"] for c in chunks} == set(self.entries) == set(profiles),
                "Discovery requires every verified domain and exactly matching profiles")
        self.index = defaultdict(list)
        for c in chunks:
            repo = c["source_repository"]
            require(c["selection_role"] == "review_only"
                    and c["source_revision"] == self.entries[repo]["source_revision"]
                    and c["source_id"] == repo + ":" + c["original_source_id"],
                    "Unverified scope or source identity")
            self.index["source_id", c["original_source_id"]].append(c)
            if c.get("canonical_record_id"):
                self.index["record_id", c["canonical_record_id"]].append(c)

    def locator(self, c):
        repo = c["source_repository"]
        rev = c["source_revision"]
        path = f.safe_path(c["source_path"])
        a, b = c["line_start"], c["line_end"]
        return {
            "chunk_id": c["chunk_id"], "repository": repo, "source_revision": rev,
            "export_revision": self.entries[repo]["export_revision"],
            "source_id": c["original_source_id"], "scoped_source_id": c["source_id"],
            "canonical_record_id": c["canonical_record_id"],
            "source_path": path, "source_blob": c["source_blob"],
            "line_start": a, "line_end": b,
            "structured_pointer": c["structured_pointer"], "source_map": c.get("source_map"),
            "authority": c["authority"], "status": c["status"], "approval_status": c["approval_status"],
            "licence": c["licence"], "selection_role": c["selection_role"],
            "permalink": f"https://github.com/{current_repository(repo)}/blob/{rev}/{quote(path, safe='/')}#L{a}-L{b}",
        }

    def search(self, query, k=10, repositories=None, method="fielded_lexical"):
        require(isinstance(query, str) and 0 < len(query) <= 1500 and bool(tokens(query)),
                "Use a nonempty bounded review question")
        require(type(k) is int and 1 <= k <= 20, "Search limit must be 1 to 20")
        require(method in ("fielded_lexical", "complementary_lexical", "conservative_clause"), "Unsupported search method")
        repos = sorted(self.entries) if repositories is None else repositories
        require(isinstance(repos, list) and bool(repos),
                "Only unique approved repositories may be selected")
        repos = list(locked_scope(repos))
        require(set(repos) <= self.entries.keys(), "Only unique approved repositories may be selected")
        rows = [c for c in self.chunks if c["source_repository"] in repos]
        profiles = {r: self.profiles[r] for r in repos}
        # No task profile silently filters the corpus. Narrowing is explicit.
        all_domains = set(repos) == self.entries.keys()
        engine = self._global_engines.get(method) if all_domains else None
        if engine is None:
            if method == "fielded_lexical":
                engine = f.v2.FieldedLexical(rows)
            elif method == "complementary_lexical":
                engine = ComplementaryLexical(rows, profiles)
            else:
                engine = MultiStage(rows, profiles)
            if all_domains:
                self._global_engines[method] = engine
        ranked = (engine.retrieve(query, k, method) if method == "conservative_clause"
                  else engine.retrieve(query, k))
        return {**base(self.lock_sha256, "search"), "method": method, "searched_repositories": sorted(repos),
                "candidate_status": "candidates_for_review" if ranked else "no_lexical_match",
                "limit": k, "hits": [self.locator(self.by_id[cid]) for cid in ranked],
                "answer_decision": None}

    def lookup(self, kind, identifier, repository=None, source_id=None, offset=0, limit=20):
        require(kind in ("source_id", "record_id"), "Use an exact source or canonical record ID")
        require(isinstance(identifier, str) and 0 < len(identifier) <= 200
                and identifier.strip() == identifier, "Invalid identifier")
        repository = locked_repository(repository)
        require(repository is None or isinstance(repository, str) and repository in self.entries,
                "Unknown repository")
        require(source_id is None or (kind == "record_id" and repository is not None
                and isinstance(source_id, str) and 0 < len(source_id) <= 200),
                "Source qualifier only for a repository-scoped record lookup")
        require(type(offset) is int and offset >= 0 and type(limit) is int and 1 <= limit <= 20,
                "Invalid lookup page")
        rows = self.index.get((kind, identifier), [])
        candidates = sorted({c["source_repository"] for c in rows})
        selected = [c for c in rows if c["source_repository"] == repository]
        sources = sorted({c["original_source_id"] for c in selected})
        if source_id is not None:
            selected = [c for c in selected if c["original_source_id"] == source_id]
        if repository is None:
            status, selected = "scope_required", []
        elif kind == "record_id" and source_id is None and len(sources) > 1:
            status, selected = "source_scope_required", []
        elif selected:
            status = "matched"
        else:
            status = "not_found"
        selected.sort(key=lambda c: (c["source_path"], c["line_start"], c["line_end"], c["chunk_id"]))
        return {**base(self.lock_sha256, "lookup"), "identifier_kind": kind,
                "repository": repository, "source_qualifier": source_id,
                "lookup_status": status, "candidate_repositories": candidates,
                "candidate_source_ids": sources, "total_matches": len(selected),
                "offset": offset, "limit": limit,
                "has_more": offset + limit < len(selected),
                "hits": [self.locator(c) for c in selected[offset:offset + limit]],
                "answer_decision": None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    route = sub.add_parser("route")
    route.add_argument("--task", required=True)
    for name in ("search", "lookup"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--repos", required=True, type=Path, help="Operator-controlled pinned clone directory")
        if name == "search":
            cmd.add_argument("--query", required=True)
            cmd.add_argument("--repository", action="append")
            cmd.add_argument("--method", choices=["fielded_lexical", "complementary_lexical", "conservative_clause"], default="fielded_lexical")
            cmd.add_argument("--limit", type=int, default=10)
        else:
            cmd.add_argument("--kind", choices=["source_id", "record_id"], required=True)
            cmd.add_argument("--id", required=True)
            cmd.add_argument("--repository")
            cmd.add_argument("--source-id")
            cmd.add_argument("--offset", type=int, default=0)
            cmd.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    try:
        lock, digest, routes = load_metadata()
        if args.operation == "route":
            result = route_plan(args.task, lock, digest, routes)
        else:
            chunks = f.load_corpus(lock, args.repos)
            profiles = json.loads((HERE / "domain_profiles.json").read_bytes())
            discovery = Discovery(chunks, lock, digest, profiles)
            if args.operation == "search":
                result = discovery.search(args.query, args.limit, args.repository, args.method)
            else:
                result = discovery.lookup(args.kind, args.id, args.repository, args.source_id,
                                          args.offset, args.limit)
    except (ValueError, KeyError, TypeError, OSError, f.subprocess.SubprocessError):
        # Never echo an untrusted query, source bytes or operator path on error.
        print("Review navigation rejected: invalid request or unavailable/mismatched pinned corpus.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
