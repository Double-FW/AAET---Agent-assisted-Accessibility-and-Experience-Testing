"""Deterministic discovery and test selection; never infer coverage."""
import hashlib
import json

def select_cases(records, ids=None):
    """Select an exact nonempty subset in canonical order; reject unknown/duplicate IDs."""
    available = [row["id"] for row in records]
    if not available or len(set(available)) != len(available):
        raise ValueError("Case definitions must contain unique IDs")
    if ids is None:
        return list(records)
    if (not isinstance(ids, (list, tuple)) or not ids or
        any(not isinstance(ident, str) or not ident.strip() for ident in ids) or len(set(ids)) != len(ids)):
        raise ValueError("Select at least one unique case ID")
    unknown = set(ids) - set(available)
    if unknown:
        raise ValueError("Unknown or unavailable case ID: " + ", ".join(sorted(unknown)))
    return [row for row in records if row["id"] in ids]


def discover(registry, *, ids=None, suite="all", status=None, tasks=(), risks=(), needs=(),
             criteria=(), query=None):
    """All supplied filters must match. Literal selection is not a coverage assessment."""
    if suite not in ("all", "0.1", "0.2", "0.3"):
        raise ValueError("Unknown suite")
    if status not in (None, "executable_pilot", "proposal_only"):
        raise ValueError("Unknown status")
    rows = registry["records"]
    if ids is not None:
        rows = select_cases(rows, ids)
    vocab = registry["selection_vocabulary"]
    filters = {"tasks": tasks, "risks": risks, "needs": needs}
    for name, values in {**filters, "criteria": criteria}.items():
        if not isinstance(values, (list, tuple)) or any(not isinstance(value, str) or not value.strip() for value in values) or len(set(values)) != len(values):
            raise ValueError("Filter values must be arrays of nonempty strings: " + name)
    for name, values in filters.items():
        missing = set(values) - set(vocab[name])
        if missing:
            raise ValueError("Unknown " + name + ": " + ", ".join(sorted(missing)))
    # Numbered criteria are original pilot mappings, not a verified standard.
    # A criterion not in this catalogue is a valid zero-result filter (unknown coverage).
    if query is not None and (not isinstance(query, str) or not query.strip()):
        raise ValueError("Query must not be blank")
    return [row for row in rows
            if (suite == "all" or row["suite"] == suite)
            and (status is None or row["status"] == status)
            and all(set(values) <= set(row["selection"][field]) for field, values in filters.items())
            and set(criteria) <= set(row["criteria"])
            and (query is None or all(word in (row["title"] + " " + row["goal"]).casefold()
                                     for word in query.casefold().split()))]


def plan(registry, **filters):
    """Draft a reviewable selection; never execute or auto-substitute a related case."""
    matched = discover(registry, **filters)
    selected = [row for row in matched if row["executable"]]
    proposals = [row for row in matched if not row["executable"]]
    selected_ids = {row["id"] for row in selected}
    return {
        "schema_version": "1.0.0",
        "status": "review_required",
        "registry_sha256": hashlib.sha256((json.dumps(registry, ensure_ascii=False, indent=2) + "\n").encode("utf-8")).hexdigest(),
        "scope": "catalogue selection only; no execution, applicability or coverage conclusion",
        "filters": {key: list(value) if isinstance(value, tuple) else value
                    for key, value in filters.items()},
        "selected": selected,
        "candidate_only": sorted(proposals, key=lambda row: (row["proposal_priority"] is None,
                          row["proposal_priority"] or 0, row["id"])),
        "not_selected_executable_ids": [row["id"] for row in registry["records"]
                                          if row["executable"] and row["id"] not in selected_ids],
        "no_executable_match": not selected,
        "review_required": ["Confirm service, task, user-stated requirements and permitted actions.",
                            "Check method, independent evidence, target support and missing coverage.",
                            "Do not infer diagnosis, applicability or a pass from a match or absence of one."],
    }
