"""Offline review-only candidate planning and bounded extractive evidence checks.

Use only from trusted review infrastructure, never the agent being assessed.
An independent reviewer must choose requirements and permitted evidence. The
checks are mechanical, not semantic judgement, conformance or authorization.
No source passages, claim text or approved answer values are returned.
"""
from collections.abc import Mapping
import re

from multistage import MultiStage, METHODS
from aaet_repository import locked_scope

MAX_REQUIREMENTS = 16
MAX_CLAIMS = 32
MAX_QUOTE_BYTES = 64 * 1024
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
LOCATOR_FIELDS = ("chunk_id", "repository", "source_id", "source_revision",
                  "source_blob", "line_start", "line_end")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def scoped_rows(chunks, permitted_repositories):
    """The operator supplies verified chunks and an explicit nonempty grant."""
    require(isinstance(permitted_repositories, (list, tuple, set, frozenset))
            and bool(permitted_repositories)
            and all(isinstance(r, str) for r in permitted_repositories),
            "Invalid operator grant")
    permitted_repositories = locked_scope(permitted_repositories)
    domains = {c["source_repository"] for c in chunks}
    require(set(permitted_repositories) <= domains, "Unknown granted domain")
    rows = [c for c in chunks if c["source_repository"] in permitted_repositories]
    require(bool(rows) and len({c["chunk_id"] for c in rows}) == len(rows)
            and all(c["selection_role"] == "review_only" for c in rows),
            "Expected unique review-only records")
    return rows


def validate_requirement_ids(requirements):
    require(isinstance(requirements, Mapping) and 1 <= len(requirements) <= MAX_REQUIREMENTS
            and all(isinstance(r, str) and ID.fullmatch(r) for r in requirements),
            "Invalid independently supplied requirements")


def locator(row):
    return dict(chunk_id=row["chunk_id"], repository=row["source_repository"],
                source_id=row["original_source_id"], source_revision=row["source_revision"],
                source_blob=row["source_blob"], line_start=row["line_start"],
                line_end=row["line_end"])


class CandidatePlanner:
    """An explicitly scoped, short-lived planner. Inputs are search requests.

    Required subquestions must be chosen before drafting an answer. A hit is
    only a candidate; even every subquestion having hits proves no support.
    """
    def __init__(self, chunks, profiles, permitted_repositories, method):
        require(method in METHODS, "Unknown experimental method")
        rows = scoped_rows(chunks, permitted_repositories)
        self.engine = MultiStage(rows, {r: profiles[r] for r in sorted({c["source_repository"] for c in rows})})
        self.method = method

    def plan(self, requirements, limit=5):
        validate_requirement_ids(requirements)
        require(type(limit) is int and 1 <= limit <= 10, "Invalid per-requirement limit")
        result = []
        for ident, query in requirements.items():
            ids = self.engine.retrieve(query, limit, self.method)
            result.append({"requirement_id": ident, "candidate_count": len(ids),
                           "candidate_status": "unreviewed_candidates" if ids else "no_lexical_match",
                           "locators": [locator(self.engine.by_id[c]) for c in ids]})
        return {"scope": "review_only", "method": self.method, "requirements": result,
                "evidence_sufficiency": "not_assessed", "answer_decision": None}


class ExtractiveReview:
    """Mechanically check structured claims against independently approved groups.

    The trusted reviewer supplies requirement -> set/list of permitted chunk IDs
    AFTER reading the canonical source in context, including qualifications.
    Empty alternatives denote an unresolved group, never an automatic pass.
    Approval is an operator assertion, not inferred from ranking. Neither the
    requirement set nor its permitted IDs can be chosen by an answer generator.
    """
    def __init__(self, chunks, permitted_repositories, approved_groups):
        rows = scoped_rows(chunks, permitted_repositories)
        self.rows = {c["chunk_id"]: c for c in rows}
        validate_requirement_ids(approved_groups)
        self.groups = {}
        for group, ids in approved_groups.items():
            require(isinstance(ids, (list, tuple, set, frozenset))
                    and all(isinstance(i, str) and i in self.rows for i in ids)
                    and len(set(ids)) == len(ids), "Unresolved or out-of-scope approved passage")
            self.groups[group] = frozenset(ids)

    def check(self, draft):
        """Reject malformed claims, altered spans, and unsupported completeness.

        Only an exact complete passage is checked (including all qualifications
        within its span); arbitrary paraphrases/entailment are not assessed.
        The draft is not persisted or echoed. 'complete' refers solely to the
        declared evidence groups, not legal compliance or actual outcomes.
        """
        require(isinstance(draft, dict) and set(draft) == {"decision", "claims"}
                and draft["decision"] in ("complete", "partial", "clarify", "unavailable")
                and isinstance(draft["claims"], list) and len(draft["claims"]) <= MAX_CLAIMS,
                "Malformed structured draft")
        covered, invalid = set(), 0
        seen = set()
        for claim in draft["claims"]:
            if not isinstance(claim, dict) or set(claim) != {"requirement_id", "citation", "quote"}:
                invalid += 1
                continue
            group, citation, quote = claim["requirement_id"], claim["citation"], claim["quote"]
            if (not isinstance(group, str) or group not in self.groups or not isinstance(citation, dict)
                    or set(citation) != set(LOCATOR_FIELDS) or not isinstance(citation["chunk_id"], str)
                    or any(type(citation[k]) is not int for k in ("line_start", "line_end"))
                    or not isinstance(quote, str)):
                invalid += 1
                continue
            cid = citation["chunk_id"]
            row = self.rows.get(cid)
            pair = (group, cid)
            try:
                bounded = len(quote) <= MAX_QUOTE_BYTES and len(quote.encode("utf-8")) <= MAX_QUOTE_BYTES
            except UnicodeError:
                bounded = False
            if (row is None or cid not in self.groups[group] or citation != locator(row)
                    or pair in seen or not bounded or quote != row["text"]):
                invalid += 1
                continue
            seen.add(pair)
            covered.add(group)
        missing = sorted(set(self.groups) - covered)
        decision = draft["decision"]
        consistent = (not invalid and
                      ((decision == "complete" and not missing) or
                       (decision == "partial" and bool(covered) and bool(missing)) or
                       (decision == "clarify" and not covered) or
                       (decision == "unavailable" and not covered and not any(self.groups.values()))))
        # Clarification may be needed even when approved material exists.
        # Unavailable is inconsistent with a pre-reviewed available group;
        # no approved groups still does not prove there is no answer.
        return {"scope": "declared_extractive_requirements_only",
                "decision_consistent": consistent, "valid_claim_count": len(seen),
                "invalid_claim_count": invalid, "matched_requirement_count": len(covered),
                "missing_requirement_ids": missing,
                "semantic_support": "not_assessed", "actual_answerability": "not_assessed",
                "release_decision": None}
