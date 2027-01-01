#!/usr/bin/env python3
"""Check symbolic selector scoring against explicit fixture enumeration."""

from functools import lru_cache
from math import isclose
from random import Random

from selector import (
    CANONICAL, FIXTURE_PIN, SCOPES, VERDICTS, WITNESSES, Plan, cells,
    expected_gain, focus_for,
)


ORDER = ("adapter", "wire", "repair", "producer", "consumer", "telemetry")
DOMAINS = {field: ("off", "on") for field in ORDER} | {"wire": ("v1", "v2", "legacy")}
ENDS = {name: max(ORDER.index(field) for field in scope) for name, scope in SCOPES.items()}
COMPLETED = tuple(
    tuple(name for name, end in ENDS.items() if end == d) for d in range(len(ORDER))
)
FRONTIERS = tuple(
    tuple(field for field in ORDER[:d] if any(
        field in SCOPES[name] and end >= d for name, end in ENDS.items()
    ))
    for d in range(len(ORDER) + 1)
)
RELEASE = {
    "wire": "v2", "producer": "on", "consumer": "on", "adapter": "on", "telemetry": "off",
}


def symbolic_gain(evidence, probes, goal):
    """Eliminate unused coordinates while retaining the needed aggregate flags."""
    allowed = DOMAINS
    if goal != "map":
        constraints = RELEASE | ({"telemetry": "on"} if goal == "instrumented" else {})
        allowed = allowed | {field: (value,) for field, value in constraints.items()}

    @lru_cache(maxsize=None)
    def visit(depth, retained, missing, gained, unknown):
        if depth == len(ORDER):
            if not gained:
                return 0.0
            if gained == missing:
                return 1.0
            close = 1 - (2 / 3) ** gained
            if unknown:
                return close
            count = len(SCOPES)
            before = (count - missing) / count
            after = before + gained / count
            return close + (1 / 3) ** gained * (after ** 2 - before ** 2)

        total = 0.0
        facts = dict(zip(FRONTIERS[depth], retained))
        field = ORDER[depth]
        for value in allowed[field]:
            facts[field] = value
            missing_here, gained_here, unknown_here = missing, gained, unknown
            for name in COMPLETED[depth]:
                key = name, tuple(facts[part] for part in SCOPES[name])
                result = evidence.get(key)
                if result == "fail":
                    break
                if result is None:
                    missing_here += 1
                    gained_here += key in probes
                if result == "unknown":
                    unknown_here = True
            else:
                child = tuple(facts[part] for part in FRONTIERS[depth + 1])
                total += visit(depth + 1, child, missing_here, gained_here, unknown_here)
        return total

    return visit(0, (), 0, 0, False), visit.cache_info()


def main():
    random = Random(484711)
    plan = Plan(FIXTURE_PIN, {})
    checks = tuple(WITNESSES)
    compared = 0
    shared_states = 0
    max_states = 0
    for index in range(36):
        plan.evidence = {cell: random.choice(VERDICTS) for cell in random.sample(checks, index % 35)}
        for goal in ("map", "release", "instrumented"):
            focus = focus_for(goal)
            for mask in random.sample(CANONICAL, 12):
                probes = frozenset(cell for cell in cells(mask) if cell not in plan.evidence)
                expected = expected_gain(plan, focus, probes)
                observed, cache = symbolic_gain(plan.evidence, probes, goal)
                if not isclose(expected, observed, rel_tol=0.0, abs_tol=1e-9):
                    raise RuntimeError(f"{goal} at {mask} disagreed: {expected} vs {observed}")
                compared += 1
                shared_states += cache.hits
                max_states = max(max_states, cache.currsize)
    print(f"{compared} matching scores; {shared_states} reused states; "
          f"maximum frontier {max(map(len, FRONTIERS))}; maximum cached states {max_states}")


if __name__ == "__main__":
    main()
