"""Minimize add-only approval updates by ordering the last prerequisites."""
from functools import lru_cache
from typing import NamedTuple

from progress import _bits


def obligations(down, team):
    """For each receiver job, the maximal sender prerequisites."""
    if team < 0 or team >> len(down):
        raise ValueError("unknown job")
    result = {}
    for j, lo in enumerate(down):
        if team >> j & 1:
            continue
        frontier = lo & team
        for i in _bits(frontier):
            frontier &= ~(down[i] ^ (1 << i))
        if frontier:
            result[j] = frontier
    return result


def completed(requirements, selected):
    """Bit mask of receiver jobs with nonempty, fully satisfied remote requirements."""
    return sum(1 << j for j, e in requirements.items() if not e & ~selected)


def charges(order, edges):
    """Exactly one notice at each distinct last prerequisite event."""
    rank = {v: i for i, v in enumerate(order)}
    return frozenset(max(_bits(e), key=rank.__getitem__) for e in edges)


class Schedule(NamedTuple):
    notices: int
    order: tuple
    support: int
    states: int
    transitions: int


def _extend(down, mask, fixed):
    """Extend a linear order on a subset, preserving its relative order."""
    result = []
    for i in fixed:
        for j in _bits(down[i] & mask):
            result.append(j)
        mask &= ~down[i]
    result.extend(_bits(mask))
    return tuple(result)


def optimize(down, edges, limit=100000, budget=1000000):
    """Take reflexive down-sets indexed in topological order and nonempty masks."""
    full = (1 << len(down))-1
    if any(x < 0 or x >> (i+1) or not x >> i & 1 for i, x in enumerate(down)):
        raise ValueError("expected topological down-sets")
    edges = tuple(sorted(set(edges)))
    if any(x <= 0 or x & ~full for x in edges):
        raise ValueError("bad obligation")
    support = 0
    for x in edges:
        support |= x
    states = calls = 0

    @lru_cache(None)
    def solve(mask):
        nonlocal states, calls
        states += 1
        if states > limit:
            raise OverflowError("state limit")
        if not mask:
            return 0, ()
        maximal = mask
        for v in _bits(mask):
            maximal &= ~(down[v] ^ (1 << v))
        best = None
        for i in _bits(maximal):
            calls += 1
            if calls > budget:
                raise OverflowError("transition limit")
            remain = mask ^ (1 << i)
            active = 0
            for x in edges:
                if not x & ~remain:
                    active |= x
            cost, seq = solve(active)
            if best is None or cost+1 < best[0]:
                best = cost+1, _extend(down, remain, seq)+(i,)
        return best

    cost, seq = solve(support)
    return Schedule(cost, _extend(down, full, seq), support.bit_count(), states, calls)
