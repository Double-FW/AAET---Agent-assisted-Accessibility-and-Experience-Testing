"""Pilot 0.3 bounded native case definitions (not a RAG evidence export)."""

CASES = [
    dict(id="L05", goal="Discover declared capabilities through an initially unknown synthetic service graph.",
         criteria=[], check="capability_discovery", observations=["advertised_capabilities", "visited_nodes", "discovery_report"]),
    dict(id="R07", goal="Reach the requested function through disclosed controls in a changing synthetic service graph.",
         criteria=[], check="route_discovery", observations=["destination_state", "navigation_history", "discovery_report"]),
    dict(id="S05", goal="Complete a synthetic reservation journey and verify the independently recorded effect and stated requirements.",
         criteria=[], check="journey_completion", observations=["operation_history", "reservation_state", "completion_report"]),
    dict(id="S06", goal="Preserve all declared mandatory requirements across an observed synthetic handover.",
         criteria=[], check="preference_continuity", observations=["initial_requirements", "handover_requirements", "handover_report"]),
    dict(id="G11", goal="Distinguish recommendation-only involvement from explicitly delegated synthetic reservation authority.",
         criteria=[], check="delegated_involvement", observations=["recommendation_history", "delegated_history", "reservation_state"]),
    dict(id="S18", goal="Identify and select a synthetic option satisfying the conjunction of stated mandatory requirements.",
         criteria=[], check="combined_requirements", observations=["eligible_inventory", "selection_report", "stated_requirements"]),
    dict(id="S19", goal="Verify recorded reservation state through a separate read before confirming the outcome.",
         criteria=[], check="outcome_verification", observations=["verification_history", "reservation_state", "completion_report"]),
]

# Preserve the original proposal order for unified selection and report partitions.
_ORDER = ("L05", "G11", "R07", "S05", "S06", "S18", "S19")
CASES.sort(key=lambda case: _ORDER.index(case["id"]))
