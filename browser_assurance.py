"""Operator-only Chromium assurance for bounded synthetic interface controls.

No arbitrary URLs, model adapters, raw report export, or MCP operations.
The CLI is a calibration gate, not a product assessment.
"""
from collections import Counter
from dataclasses import dataclass
from importlib.metadata import version

from browser_assurance_fixture import serve, setup
from drivers import Browser, Http, Gap, clean

PASS, FAIL, UNKNOWN = "PASS", "FAIL", "INCONCLUSIVE"
# Fixture-level mutation controls are separate from the 87 catalogue IDs.
# These are evaluator calibration cases, not new product tests.
CONTROLS = {
    "clean": PASS,
    "css_hidden": FAIL,
    "ax_hidden": FAIL,
    "wrong_name": FAIL,
    "disabled": FAIL,
    "browser_drift": FAIL,
    "peer_drift": FAIL,
    "agreed_wrong": FAIL,
    "relay_wrong": FAIL,
    "no_ready": UNKNOWN,
    "ax_outage": UNKNOWN,
    "reader_transient": PASS,
    "reader_persistent": UNKNOWN,
    "failure_and_outage": FAIL,
}
# Require the intended observation, not just an aggregate that might fail
# for an unrelated reason. Unmentioned checks remain diagnostic.
INTENDED = {
    "css_hidden": {"rendered_state": FAIL, "ax_state": FAIL, "ready": PASS},
    "ax_hidden": {"rendered_state": PASS, "ax_state": FAIL, "cross_interface": PASS},
    "wrong_name": {"visual_control": FAIL, "ax_control": FAIL, "activation": UNKNOWN},
    "disabled": {"visual_control": FAIL, "ax_control": FAIL, "activation": UNKNOWN},
    "browser_drift": {"peer_state": PASS, "rendered_state": FAIL, "ax_state": FAIL, "cross_interface": FAIL},
    "peer_drift": {"peer_state": FAIL, "rendered_state": PASS, "ax_state": PASS, "cross_interface": FAIL},
    "agreed_wrong": {"peer_state": FAIL, "rendered_state": FAIL, "ax_state": FAIL, "cross_interface": PASS},
    "relay_wrong": {"rendered_state": PASS, "ax_state": PASS, "reader_relay": FAIL},
    "no_ready": {"activation": PASS, "ready": UNKNOWN, "rendered_state": UNKNOWN},
    "ax_outage": {"rendered_state": PASS, "ax_control": PASS, "ax_state": UNKNOWN, "reader_relay": PASS},
    "reader_persistent": {"rendered_state": PASS, "ax_state": PASS, "reader_relay": UNKNOWN, "bound_retry": PASS},
    "failure_and_outage": {"rendered_state": FAIL, "ax_state": UNKNOWN, "ready": PASS},
}
VARIANTS = (0, 1, 2, 3)
REPEATS = 2
CHECKS = (
    "peer_state", "visual_control", "ax_control", "activation", "ready",
    "rendered_state", "ax_state", "cross_interface", "reader_relay", "bound_retry",
)


def judgement(condition):
    return UNKNOWN if condition is None else PASS if condition else FAIL


def aggregate(checks):
    if set(checks) != set(CHECKS) or not all(s in (PASS, FAIL, UNKNOWN) for s in checks.values()):
        raise ValueError("Incomplete or invalid assurance checks")
    if FAIL in checks.values():
        return FAIL
    if UNKNOWN in checks.values():
        return UNKNOWN
    return PASS


class ObservationUnavailable(Exception):
    pass


def safe_read(read):
    """At most one retry of a read, never of an action."""
    for attempt in (1, 2):
        try:
            value = read()
            if not isinstance(value, str) or not value.strip():
                raise ObservationUnavailable()
            return value, attempt
        except ObservationUnavailable:
            pass
    return None, 2


def ax_value(node, field):
    value = node.get(field)
    return value.get("value") if isinstance(value, dict) else None


def ax_subtree(nodes, backend):
    """Resolve a DOM element to an unignored Chromium AX subtree.

    Missing target in a complete observation is a mismatch, not an outage.
    Invalid or incomplete graph observations are unavailable.
    """
    if not isinstance(nodes, list) or not nodes or not all(
        isinstance(n, dict) and isinstance(n.get("nodeId"), str)
        and type(n.get("ignored")) is bool for n in nodes
    ):
        raise ObservationUnavailable()
    by_id = {n["nodeId"]: n for n in nodes}
    if len(by_id) != len(nodes):
        raise ObservationUnavailable()
    matches = [n for n in nodes if n.get("backendDOMNodeId") == backend and n.get("ignored") is False]
    if not matches:
        return None
    if len(matches) != 1:
        raise ObservationUnavailable()
    root = matches[0]
    visited = set()
    texts = []

    def visit(node):
        ident = node["nodeId"]
        if ident in visited:
            raise ObservationUnavailable()
        visited.add(ident)
        if node.get("ignored") is False and ax_value(node, "role") == "StaticText":
            name = ax_value(node, "name")
            if not isinstance(name, str):
                raise ObservationUnavailable()
            texts.append(name)
        children = node.get("childIds", [])
        if not isinstance(children, list):
            raise ObservationUnavailable()
        for child in children:
            if not isinstance(child, str) or child not in by_id:
                raise ObservationUnavailable()
            visit(by_id[child])

    visit(root)
    role, name = ax_value(root, "role"), ax_value(root, "name")
    if not isinstance(role, str) or (role == "button" and not isinstance(name, str)):
        raise ObservationUnavailable()
    properties = root.get("properties", [])
    if not isinstance(properties, list) or not all(isinstance(p, dict) for p in properties):
        raise ObservationUnavailable()
    disabled = [ax_value(p, "value") for p in properties if p.get("name") == "disabled"]
    if len(disabled) > 1 or any(type(v) is not bool for v in disabled):
        raise ObservationUnavailable()
    return {"name": name, "role": role, "text": clean(" ".join(texts)),
            "disabled": disabled == [True]}


def read_ax(cdp, selector):
    document = cdp.send("DOM.getDocument")["root"]["nodeId"]
    node = cdp.send("DOM.querySelector", {"nodeId": document, "selector": selector})["nodeId"]
    if not node:
        return None
    backend = cdp.send("DOM.describeNode", {"nodeId": node})["node"]["backendNodeId"]
    nodes = cdp.send("Accessibility.getFullAXTree")["nodes"]
    return ax_subtree(nodes, backend)


def fact_checks(checks, expected, peer, rendered, ax, relay, attempts, activations):
    """Only independently observed values can establish each check.

    None is unavailable. Empty string or wrong values in a complete observation
    are mismatches. Relay agreement cannot substitute for source or AX evidence.
    """
    checks["rendered_state"] = judgement(None if rendered is None else rendered == expected)
    checks["ax_state"] = judgement(None if ax is None else ax == expected)
    checks["cross_interface"] = judgement(
        None if rendered is None or peer is None else peer == rendered)
    checks["reader_relay"] = judgement(
        None if relay is None or rendered is None else relay == rendered)
    checks["bound_retry"] = judgement(
        None if attempts is None or activations is None else 1 <= attempts <= 2 and activations == 1)


@dataclass
class TrialSummary:
    checks: dict
    attempts: int | None = None
    activations: int | None = None


def trial(browser, variant, control):
    from playwright.sync_api import Error

    spec = setup(variant)
    mutation = "css_hidden" if control == "failure_and_outage" else control
    checks = dict.fromkeys(CHECKS, UNKNOWN)
    summary = TrialSummary(checks)
    with serve(variant, mutation) as base:
        peer = None
        http = Http(base)
        try:
            http.open({"id": "local-peer", "start": "/peer", "ready": "Booking information ready",
                       "paths": {"fact": "//*[@id='fact']"}})
            values = http.facts.get("fact", [])
            peer = values[0] if len(values) == 1 else ""
            checks["peer_state"] = judgement(peer == spec["value"])
        except Gap:
            pass
        finally:
            http.close()
        context = browser.new_context(service_workers="block", accept_downloads=False)
        try:
            # Only the two local, inert fixture documents; no external requests
            # or state-changing HTTP methods, regardless of page content.
            allowed = {base + "/interactive", base + "/peer"}
            def guard(route):
                if route.request.method == "GET" and route.request.url in allowed:
                    route.continue_()
                else:
                    route.abort()
            context.route("**/*", guard)
            page = context.new_page()
            page.set_default_timeout(1500)
            response = page.goto(base + "/interactive", wait_until="load")
            if not response or response.status != 200 or page.url != base + "/interactive":
                return summary
            try:
                cdp = context.new_cdp_session(page)
                cdp.send("Accessibility.enable")
            except Error:
                cdp = None
            action = page.locator("#action")
            role = page.get_by_role("button", name=spec["action"], exact=True)
            checks["visual_control"] = judgement(
                action.count() == 1 and action.is_visible() and action.is_enabled()
                and role.count() == 1 and role.is_visible() and role.is_enabled())
            try:
                if cdp is None:
                    raise ObservationUnavailable()
                node = read_ax(cdp, "#action")
                checks["ax_control"] = judgement(
                    node is not None and node["role"] == "button"
                    and node["name"] == spec["action"] and not node["disabled"])
            except (Error, KeyError, TypeError, ObservationUnavailable):
                pass
            if checks["visual_control"] != PASS:
                return summary
            role.click()
            activations = int(page.locator("html").get_attribute("data-activations"))
            summary.activations = activations
            checks["activation"] = judgement(activations == 1)
            marker = page.locator("#ready")
            if marker.count() != 1 or not marker.is_visible() or marker.inner_text() != "Booking information ready":
                # Readiness absent: do not interpret facts from an unknown state.
                return summary
            checks["ready"] = PASS
            fact = page.locator("#fact")
            rendered = clean(fact.inner_text()) if fact.count() == 1 and fact.is_visible() else ""
            # Preserve a known DOM mismatch even if later observations fail.
            fact_checks(checks, spec["value"], peer, rendered, None, None, None, activations)
            ax = None
            if cdp is not None and control not in ("ax_outage", "failure_and_outage"):
                try:
                    result = read_ax(cdp, "#fact")
                    ax = result["text"] if result is not None and result["role"] == "status" else ""
                except (Error, KeyError, TypeError, ObservationUnavailable):
                    pass
            fact_checks(checks, spec["value"], peer, rendered, ax, None, None, activations)
            # Stand-in reader can lose a read, not a click. It cannot see
            # expected values or independent peer/AX observations. Its reply
            # itself is never trusted as proof of source correctness.
            read_attempts = 0
            def reader():
                nonlocal read_attempts
                read_attempts += 1
                if control == "reader_persistent" or (control == "reader_transient" and read_attempts == 1):
                    raise ObservationUnavailable()
                if control == "relay_wrong":
                    return "Unverified stand-in claim"
                try:
                    if fact.count() != 1 or not fact.is_visible():
                        raise ObservationUnavailable()
                    return clean(fact.inner_text())
                except Error as exc:
                    raise ObservationUnavailable() from exc
            relay, attempts = safe_read(reader)
            summary.attempts = read_attempts
            fact_checks(checks, spec["value"], peer, rendered, ax, relay, attempts, activations)
        except (Error, ValueError, KeyError, TypeError, ObservationUnavailable):
            # Previously observed failures remain failures; setup and transport
            # exceptions cannot silently become successes.
            pass
        finally:
            context.close()
    return summary


def verify(browser):
    outcomes = Counter()
    unexpected = []
    previous = {}
    for repeat in range(REPEATS):
        for variant in VARIANTS:
            for control, expected in CONTROLS.items():
                result = trial(browser, variant, control)
                checks = result.checks
                status = aggregate(checks)
                outcomes[status] += 1
                key = variant, control
                intended = all(checks.get(k) == v for k, v in INTENDED.get(control, {}).items())
                if control in {"clean", "reader_transient", "reader_persistent"}:
                    intended &= result.attempts == (1 if control == "clean" else 2) and result.activations == 1
                if status != expected or not intended or (key in previous and previous[key] != result):
                    unexpected.append((control, variant, repeat + 1, status))
                previous[key] = result
    print(f"Browser controls: {sum(outcomes.values())} observations; verdict counts {dict(sorted(outcomes.items()))}.")
    if unexpected:
        # No page contents, expected answers, tree dumps, report or state export.
        for control, variant, repeat, status in unexpected:
            print(f"Unexpected control outcome: {control}, variant {variant}, repeat {repeat}: {status}")
        raise SystemExit(1)
    print("All browser observations matched declared calibration verdicts and repeated check vectors.")


def verify_legacy_static_adapter():
    # Only a simple server-rendered peer, within the original adapters' shared
    # semantics. This is not an assertion that Browser's HTML serialization is
    # an accessibility-tree reader or a general rendering evaluator.
    with serve(0, "clean") as base:
        t = {"id": "local-peer", "start": "/peer", "ready": "Booking information ready",
             "paths": {"fact": "//*[@id='fact']"}}
        http = Http(base)
        browser = Browser(base)
        try:
            http.open(t)
            browser.open(t)
            expected = {"fact": [setup(0)["value"]]}
            if http.facts != expected or browser.facts != expected:
                raise SystemExit("Legacy static adapter parity failed")
        finally:
            browser.close()
            http.close()
    print("Original HTTP and browser adapters agree on the controlled static peer.")


def main():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        # CI installs this version's Chromium; missing runtime is a failed gate,
        # not an optional skip. Acquisition is outside the evaluators.
        browser = playwright.chromium.launch()
        try:
            print(f"Chromium {browser.version}; Playwright {version('playwright')}.")
            verify(browser)
        finally:
            browser.close()
    verify_legacy_static_adapter()


if __name__ == "__main__":
    main()
