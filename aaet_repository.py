"""Current AAET locator and the exact historic federated snapshot identity.

The alias applies to domain selection and current GitHub destinations only.
Never rewrite frozen chunk IDs, source identities, hashes or citation claims.
"""
CURRENT = "Double-FW/AAET---Agent-assisted-Accessibility-and-Experience-Testing"
HISTORICAL = CURRENT + "-"


def current_repository(repository):
    return CURRENT if repository == HISTORICAL else repository


def locked_repository(repository):
    return HISTORICAL if repository == CURRENT else repository


def locked_scope(repositories):
    """Reject duplicate aliases rather than silently widening a scope."""
    names = tuple(repositories)
    if any(not isinstance(name, str) for name in names):
        raise ValueError("Invalid repository identity")
    normalised = tuple(locked_repository(name) for name in names)
    if len(set(normalised)) != len(normalised):
        raise ValueError("Duplicate repository identity")
    return normalised
