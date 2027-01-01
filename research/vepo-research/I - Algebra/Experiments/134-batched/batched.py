"""Certify pair compatibility via independent-set queries on hidden directions."""

from dataclasses import dataclass
from itertools import combinations
from math import lcm


@dataclass(frozen=True)
class Resolution:
    components: tuple
    calls: int
    passes: int
    failures: int
    peak_product: int


def _cover(groups, pending):
    # Conditional expectation of covered pending edges, scaled to integers.
    unit = lcm(*map(len, groups))
    mass = {v: unit//len(g) for g in groups for v in g}
    adj = {v: [] for v in mass}
    for v, w in pending:
        adj[v].append(w)
        adj[w].append(v)
    selected = []
    for group in groups:
        best = max(group, key=lambda v: sum(mass[w] for w in adj[v]))
        for v in group:
            mass[v] = unit if v == best else 0
        selected.append(best)
    return selected


def _edge(batch, test):
    # Find the first failing prefix. Everything before its last item passes.
    lo, hi = 1, len(batch)
    while hi-lo > 1:
        mid = (lo+hi)//2
        if test(batch[:mid]):
            lo = mid
        else:
            hi = mid
    last = batch[hi-1]
    lo, hi = 0, hi-1
    while hi-lo > 1:
        mid = (lo+hi)//2
        if test(batch[:mid]+[last]):
            lo = mid
        else:
            hi = mid
    return batch[hi-1], last


def resolve(sizes, compatible):
    """Return graph components after contracting the given initial blocks.

    Direction (i,k) means alternative k in block i. A batch passes iff
    no pair in it conflicts. Never ask for two directions in one live
    component. Each initial block must have at least one direction.
    """
    sizes = tuple(sizes)
    if any(type(n) is not int or n < 1 for n in sizes):
        raise ValueError("invalid direction count")
    groups = {i: [(i, k) for k in range(n)] for i, n in enumerate(sizes)}
    owner = list(range(len(sizes)))
    pending = {(x, y) for a, b in combinations(groups.values(), 2) for x in a for y in b}
    calls = passed = failed = peak = 0

    def test(batch):
        nonlocal calls
        calls += 1
        return compatible(tuple(batch))

    while pending:
        current = list(groups.values())
        a, b = sorted(map(len, current))[-2:]
        peak = max(peak, a*b)
        batch = _cover(current, pending)
        if test(batch):
            passed += 1
            pending.difference_update(combinations(sorted(batch), 2))
        else:
            failed += 1
            x, y = _edge(batch, test)
            keep, drop = sorted((owner[x[0]], owner[y[0]]))
            groups[keep].extend(groups.pop(drop))
            owner = [keep if t == drop else t for t in owner]
            pending = {(x, y) for x, y in pending if owner[x[0]] != owner[y[0]]}
    components = tuple(tuple(i for i, t in enumerate(owner) if t == j) for j in groups)
    return Resolution(components, calls, passed, failed, peak)
