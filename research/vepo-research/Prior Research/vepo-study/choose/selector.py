"""Diagnostic check selection for the pinned, closed repository-space fixture."""

from dataclasses import dataclass


AXES = (
    ("modern", "wire", "v2"), ("legacy", "wire", "legacy"),
    ("producer", "producer", "on"), ("producer_alias", "producer", "on"),
    ("consumer", "consumer", "on"), ("repair", "repair", "on"),
    ("adapter", "adapter", "on"), ("telemetry", "telemetry", "on"),
)
BITS = {name: 1 << i for i, (name, _, _) in enumerate(AXES)}
BASE = {field: "v1" if field == "wire" else "off" for _, field, _ in AXES}
SCOPES = {
    "wire_compatibility": ("wire", "producer", "consumer", "repair"),
    "adapter_requirement": ("wire", "adapter"),
    "telemetry_feed": ("consumer", "telemetry"),
}
VERDICTS = ("pass", "unknown", "fail")
ALL = range(1 << len(BITS))


def fields(mask):
    if mask & 3 == 3:
        return None
    return BASE | {field: value for name, field, value in AXES if BITS[name] & mask}


def cells(mask):
    facts = fields(mask)
    return tuple((name, tuple(facts[field] for field in scope)) for name, scope in SCOPES.items())


def status(keys, evidence):
    observed = {evidence.get(key) for key in keys}
    if "fail" in observed:
        return "fail"
    if None in observed:
        return "unobserved"
    return "unknown" if "unknown" in observed else "pass"


CLEAN = tuple(mask for mask in ALL if fields(mask) is not None)
CANONICAL = tuple(mask for mask in CLEAN if mask & BITS["producer_alias"] == 0)
WITNESSES = {
    cell: min(mask for mask in CANONICAL if cell in cells(mask))
    for canonical in CANONICAL for cell in cells(canonical)
}


@dataclass(frozen=True)
class Pin:
    base: str
    ordered_axes: tuple
    verifier: str
    runner: str
    generation: int = 0


# Only this closed fixture has established composition and scope premises.
FIXTURE_PIN = Pin(
    '9b92ccf3b0762942a3c27c1bab1ca56a63f31c72',
    (
        ('fixture-base', '1cea499632d3a95fb0afc7ea35d19eae9c339c20ebeba1bc267030d995746863'),
        ('modern', '17b49d5fffb00bb161a944a2755cc08c4521586ae54e24677b148614f4429fff'),
        ('legacy', 'e6dd4f06851f61d08673fa1edc18c69166ca9ac624d9762494cee31233c6d156'),
        ('producer', 'a096f601757d3e6b688bc3c610770b10fbf4e5134c6ebeddbee252d137a2db2a'),
        ('producer_alias', '12c1471ca856ed21911c4a2b971cd750906914bedc8e233de61613918028bff4'),
        ('consumer', '163c575b5e91a4484ef69f55727258d1809e3746c34987464f8c916e762354cb'),
        ('repair', 'bf56a93d1b6859198451a8960968339814bb2c4a4d15a36261b6066f01e03ca6'),
        ('adapter', '87b0da1ad86f7d297d146d6ae8496da0244207e46a39fae6b792e3a9f60ffdd4'),
        ('telemetry', 'c6e9674b442d7e333f75833ed7dd0c5f3d9367aa0fc61db61e9af9af7ab8cac4'),
    ),
    '8a0974de59f46582b4173b53fe50341bd6e01200eb70a8523d25c46edf7deab9',
    '0b71cf9abaa2d0dea863d96c516d82ea679f6bc2b49ac43b7f97e9d6b1cab5fb',
)


@dataclass(frozen=True)
class Query:
    mask: int
    checks: tuple


@dataclass(frozen=True)
class Receipt:
    pin: Pin
    query: Query
    delta_id: str
    verdicts: tuple


class Plan:
    def __init__(self, pinned, delta_ids, share=True):
        self.pinned = pinned
        self.delta_ids = dict(delta_ids)
        self.share = share and pinned == FIXTURE_PIN
        self.invalidated = False
        self.evidence = {}

    def invalidate(self):
        self.invalidated = True
        self.evidence.clear()

    def guard(self, live):
        if live != self.pinned:
            self.invalidate()
        return not self.invalidated

    def keys(self, mask):
        if self.share:
            return cells(mask)
        return tuple((name, mask) for name in SCOPES)

    def classify(self, mask, live):
        if not self.guard(live):
            return "unobserved"
        if self.share and fields(mask) is None:
            return "conflict"
        return status(self.keys(mask), self.evidence)

    def outstanding(self, mask, live):
        if not self.guard(live) or mask not in self.delta_ids:
            return ()
        return tuple(key for key in self.keys(mask) if key not in self.evidence)

    def accept(self, live, query, receipt):
        if not self.guard(live) or receipt.pin != self.pinned:
            return False
        keys = self.outstanding(query.mask, live)
        if (
            receipt.query != query or not keys
            or self.delta_ids.get(query.mask) != receipt.delta_id
            or query.checks != tuple(key[0] for key in keys)
            or len(receipt.verdicts) != len(keys)
            or any(value not in VERDICTS for value in receipt.verdicts)
        ):
            return False
        self.evidence.update(zip(keys, receipt.verdicts))
        return True

    def audit_exact(self, live, receipt):
        query = receipt.query
        if (
            not self.guard(live)
            or receipt.pin != self.pinned
            or query.checks != tuple(SCOPES)
            or query.mask not in self.delta_ids
            or receipt.delta_id != self.delta_ids[query.mask]
            or len(receipt.verdicts) != len(SCOPES)
            or any(value not in VERDICTS for value in receipt.verdicts)
        ):
            return False
        for key, actual in zip(self.keys(query.mask), receipt.verdicts):
            if self.evidence.get(key, actual) != actual:
                self.invalidate()
                return False
        return True


def expected_gain(plan, focus, probed):
    """Ternary prior ranks requests only. Certificates require observed cells."""
    total = 0.0
    probes = set(probed)
    for mask, weight in focus.items():
        keys = plan.keys(mask)
        if status(keys, plan.evidence) != "unobserved":
            continue
        missing = {key for key in keys if key not in plan.evidence}
        gained = len(missing & probes)
        if not gained:
            continue
        # Closed when all cells are known or a fail absorbs remaining uncertainty.
        closed = 1.0 if gained == len(missing) else 1 - (2 / 3) ** gained
        step = 0.0
        if gained < len(missing) and all(
            plan.evidence.get(key) in (None, "pass") for key in keys
        ):
            # Discount future success by the chance all newly observed cells pass.
            before = (len(keys) - len(missing)) / len(keys)
            after = before + gained / len(keys)
            step = (1 / 3) ** gained * (after ** 2 - before ** 2)
        total += weight * (closed + step)
    return total


def next_query(plan, live, focus, policy, random=None):
    if not plan.guard(live):
        return None
    possible = CANONICAL if plan.share else tuple(sorted(plan.delta_ids))
    requests = {
        mask: keys for mask in possible if (keys := plan.outstanding(mask, live))
    }
    if not requests:
        return None
    if policy == "fixed_projection":
        outstanding = min(WITNESSES[cell] for keys in requests.values() for cell in keys)
        chosen = outstanding
    elif policy == "coverage":
        def score(mask):
            probes = set(requests[mask])
            return sum(
                weight * len(probes.intersection(plan.keys(candidate)))
                for candidate, weight in focus.items()
                if plan.classify(candidate, live) == "unobserved"
            )
        chosen = max(requests, key=score)
    elif policy == "adaptive":
        chosen = max(requests, key=lambda mask: expected_gain(plan, focus, requests[mask]))
    elif policy == "exact_goal_first":
        chosen = max(requests, key=lambda mask: focus.get(mask, 0))
    elif policy == "random_projection":
        chosen = random.choice(tuple(requests))
    else:
        raise ValueError(f"unknown policy {policy}")
    return Query(chosen, tuple(key[0] for key in requests[chosen]))


def focus_for(goal):
    """The task determines utility and does not supply any verdict to the policy."""
    if goal == "map":
        return dict.fromkeys(CANONICAL, 1)
    main = BITS["modern"] | BITS["producer"] | BITS["consumer"] | BITS["adapter"]
    if goal == "instrumented":
        main |= BITS["telemetry"]
    return {
        mask: 1 for mask in CANONICAL
        if mask & main == main and (
            goal == "instrumented" or mask & BITS["telemetry"] == 0
        )
    }
