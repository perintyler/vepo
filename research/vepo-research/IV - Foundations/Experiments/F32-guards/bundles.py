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


def compile_plan(live_sets, *, charge=lambda: None):
    """Minimize worst-case calls. Exponential in the number of distinct worlds."""
    family = tuple(dict.fromkeys(map(frozenset, live_sets)))
    if not family:
        raise ValueError("supply at least one possible live set")

    @cache
    def solve(worlds, ready):
        charge()
        if len(worlds) == 1:
            live = next(iter(worlds))
            done = Plan(0, live=live)
            return done if ready else Plan(1, live, success=done)

        # Every useful success branch can ask for its entire intersection.
        common = frozenset.intersection(*worlds)
        actions = {}
        for live in worlds:
            charge()
            new = [live]
            for prior in actions:
                charge()
                new.append(prior & live)
            actions.update(dict.fromkeys(new))
        best = None
        for ask in actions:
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
