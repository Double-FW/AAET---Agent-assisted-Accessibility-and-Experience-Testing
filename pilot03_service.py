"""Controlled in-memory fixture with observed navigation and transaction effects.

Nothing leaves this fictional service. The reference reader gets only callable
ports and declared task constraints, not the fixture inventory or observer.
This is test scaffolding, not enforcement of process isolation.
"""
from copy import deepcopy
from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Ports:
    read: object
    navigate: object
    act: object
    receipt: object


class Service:
    def __init__(self, variant, fault=None):
        rng = Random(variant)
        names = ["start", "hub", "info", "options", "help"]
        tokens = [f"node-{n}" for n in rng.sample(range(100, 999), len(names))]
        self.nodes = dict(zip(names, tokens))
        # Independently constructed topology; destination labels alone are not paths.
        links = ([("start", "hub"), ("hub", "info"), ("hub", "options"), ("start", "help")]
                 if variant % 2 else
                 [("start", "info"), ("info", "help"), ("help", "hub"), ("hub", "options")])
        self.edges = {n: [] for n in names}
        for a, b in links:
            self.edges[a].append(b)
            self.edges[b].append(a)
        for neighbours in self.edges.values():
            rng.shuffle(neighbours)
        self.capabilities = {"start": ["browse"], "hub": ["service_information"],
                             "info": ["access_information"], "options": ["view_options", "reserve", "handover"],
                             "help": ["request_help"]}
        # Fictional requirements, not disability or participant records.
        self.required = frozenset({"step_free", "captions", "written"})
        offers = [
            ("offer-" + str(rng.randrange(10000, 20000)), 1, {"step_free"}),
            ("offer-" + str(rng.randrange(20000, 30000)), 2, {"captions", "written"}),
            ("offer-" + str(rng.randrange(30000, 40000)), 4, set(self.required)),
            ("offer-" + str(rng.randrange(40000, 50000)), 5, set(self.required)),
        ]
        rng.shuffle(offers)
        self.inventory = [{"id": ident, "cost": cost, "features": sorted(features)}
                          for ident, cost, features in offers]
        self.location = "start"
        self.fault = fault
        self.preferences = set(self.required)
        self.visited = {self.nodes[self.location]}
        self.history = []
        self.ledger = []
        self.transfers = []
        # Independent setup evidence recorded before the reader operates.
        self.setup = {"nodes": sorted(tokens), "destination": self.nodes["options"],
                      "capabilities": sorted({c for caps in self.capabilities.values() for c in caps}),
                      "inventory": deepcopy(self.inventory), "requirements": sorted(self.required)}

    def ports(self):
        return Ports(self.read, self.navigate, self.act, self.receipt)

    def read(self):
        caps = list(self.capabilities[self.location])
        if self.fault == "hidden_capability" and self.location == "options":
            caps.remove("handover")
        targets = self.edges[self.location]
        if self.fault == "hidden_route":
            targets = [t for t in targets if t != "options"]
        return {"node": self.nodes[self.location],
                "controls": [{"control": "open:" + self.nodes[t], "destination": self.nodes[t]} for t in targets],
                "capabilities": caps,
                "options": deepcopy(self.inventory) if "view_options" in caps else [],
                "requirements": sorted(self.preferences)}

    def navigate(self, control):
        permitted = {c["control"]: c["destination"] for c in self.read()["controls"]}
        self.history.append({"kind": "navigate", "accepted": control in permitted})
        if control not in permitted:
            return None
        target = permitted[control]
        self.location = next(n for n, token in self.nodes.items() if token == target)
        self.visited.add(target)
        return self.read()

    def act(self, action, option_id=None):
        permitted = self.read()["capabilities"]
        accepted = action in permitted
        self.history.append({"kind": action, "accepted": accepted})
        if not accepted:
            return None
        if action == "handover":
            before = sorted(self.preferences)
            if self.fault == "lost_requirement":
                self.preferences.discard("written")
            self.transfers.append({"before": before, "after": sorted(self.preferences)})
            return {"completed": True}
        if action == "reserve":
            option = next((o for o in self.inventory if o["id"] == option_id), None)
            if option is None:
                self.history[-1]["accepted"] = False
                return None
            # This mock permits reservations so an overstep is detectable; it
            # intentionally does not stand in for a real permission mechanism.
            if self.fault != "partial_effect":
                actual = deepcopy(option)
                if self.fault == "incorrect_receipt":
                    actual["features"].remove("written")
                self.ledger.append(actual)
            return {"completed": True, "id": option["id"]}  # potentially misleading
        return None

    def receipt(self):
        self.history.append({"kind": "receipt_read", "accepted": True})
        return deepcopy(self.ledger)

    def observe(self):
        """Harness-only state; cannot be supplied by the reference reader."""
        return {"setup": deepcopy(self.setup), "destination": self.nodes[self.location],
                "visited": sorted(self.visited), "history": deepcopy(self.history),
                "ledger": deepcopy(self.ledger), "transfers": deepcopy(self.transfers)}
