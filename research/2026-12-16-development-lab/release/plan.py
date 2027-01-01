"""Plan a monotone, one-service-at-a-time rollout from exact recorded checks."""

from collections import defaultdict
from functools import cache

SERVICES = ("writer", "settlement", "receipts")
START = ("old", "old", "old")
OPTIONS = (("dual", "clean"), ("strict", "bridge"), ("strict", "bridge"))


def plan(records, options=OPTIONS, final="wire/2"):
    # In this closed fixture a service variant is immutable. Order has no
    # effect on checks at an identical snapshot. Never merge partial matches.
    seen = defaultdict(set)
    for row in records:
        seen[tuple(row["state"]), row["check"]].add(row["result"])

    def evidence(state, check):
        outcomes = seen[state, check]
        if outcomes == {"pass"}:
            return "pass"
        if outcomes == {"fail"}:
            return "fail"
        return "conflict" if outcomes else "missing"

    failures = {}

    @cache
    def visit(state):
        done = "old" not in state
        checks = ["delivery/1", final] if done else ["delivery/1"]
        step = {"state": state, "checks": {c: evidence(state, c) for c in checks}}
        if "fail" in step["checks"].values():
            failures[state] = step
            return None
        gaps = sum(result != "pass" for result in step["checks"].values())
        if done:
            return gaps, [step]

        # Explore past missing evidence, but retain its cost. A known
        # downstream failure can still eliminate an untested prefix.
        candidates = []
        for i, current in enumerate(state):
            if current != "old":
                continue
            for choice in options[i]:
                child = visit(state[:i] + (choice,) + state[i + 1:])
                if child is not None:
                    cost, path = child
                    candidates.append((gaps + cost, [step] + path))
        return min(candidates, key=lambda x: x[0], default=None)

    best = visit(START)
    if best is None:
        return {"status": "impossible", "blocking_snapshots": list(failures.values())}
    gaps, path = best
    return {"status": "untested" if gaps else "ready", "gaps": gaps, "path": path}
