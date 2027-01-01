"""Compile binary bundle probes for an explicit family of readable path sets."""
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)
class Plan:
    depth: int
    request: frozenset = frozenset()
    success: "Plan | None" = None
    failure: "Plan | None" = None
    live: "frozenset | None" = None


def _family(live_sets):
    worlds = tuple(dict.fromkeys(map(frozenset, live_sets)))
    if not worlds:
        raise ValueError("supply at least one possible live set")
    return worlds


def _intersections(worlds, charge):
    actions = {}
    for live in worlds:
        charge()
        new = [live]
        for prior in actions:
            charge()
            new.append(prior & live)
        actions.update(dict.fromkeys(new))
    return actions


def compile_plan(live_sets, *, charge=lambda: None):
    """Minimize worst-case calls. Exponential in the number of distinct worlds."""
    family = _family(live_sets)

    @cache
    def solve(worlds, ready):
        charge()
        if len(worlds) == 1:
            live = next(iter(worlds))
            done = Plan(0, live=live)
            return done if ready else Plan(1, live, success=done)

        # Every useful success branch can ask for its entire intersection.
        common = frozenset.intersection(*worlds)
        best = None
        for ask in _intersections(worlds, charge):
            if ask == common:
                continue
            charge()
            yes = tuple(world for world in worlds if ask <= world)
            no = tuple(world for world in worlds if not ask <= world)
            left = solve(yes, True)
            right = solve(no, ready and frozenset.intersection(*no) == common)
            depth = 1 + max(left.depth, right.depth)
            if best is None or depth < best.depth:
                best = Plan(depth, ask, left, right)
        return best

    return solve(family, not frozenset.intersection(*family))


def collect(plan, probe):
    """Return all observed labels. The probe accepts a frozenset and erases as None."""
    labels = {}
    while plan.depth:
        answer = probe(plan.request)
        if answer is None:
            if plan.failure is None:
                raise ValueError("unexpected erasure")
            plan = plan.failure
            continue
        if (not isinstance(answer, Mapping) or set(answer) != plan.request
                or any(labels[k] != answer[k] for k in plan.request & labels.keys())):
            raise ValueError("incomplete or inconsistent observation")
        labels.update(answer)
        plan = plan.success
    if labels.keys() != plan.live:
        raise ValueError("incomplete terminal observation")
    return labels


def fixed_plan(live_sets, *, charge=lambda: None):
    """Minimum nonadaptive schedule. Exact exponential search for small systems."""
    worlds = _family(live_sets)
    actions = tuple(q for q in _intersections(worlds, charge) if q)
    clauses = set()
    for live in worlds:
        for path in live:
            choices = 0
            for i, query in enumerate(actions):
                charge()
                if path in query and query <= live:
                    choices |= 1 << i
            clauses.add(choices)

    # Covering an inclusion-minimal clause also covers all its supersets.
    essential = []
    for choices in sorted(clauses, key=lambda x: (x.bit_count(), x)):
        for prior in essential:
            charge()
            if prior & choices == prior:
                break
        else:
            essential.append(choices)

    @cache
    def cover(remaining):
        charge()
        if not remaining:
            return ()
        choices = remaining[0]
        best = None
        while choices:
            charge()
            bit = choices & -choices
            choices -= bit
            tail = cover(tuple(c for c in remaining if not c & bit))
            if best is None or 1 + len(tail) < len(best):
                best = (actions[bit.bit_length() - 1],) + tail
        return best

    return cover(tuple(essential))
