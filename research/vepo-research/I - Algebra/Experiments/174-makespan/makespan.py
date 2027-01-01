"""Minimize concurrent recovery tags at a fixed unit-job makespan."""
from collections import Counter
from dataclasses import dataclass

from events import _match


@dataclass(frozen=True)
class Schedule:
    levels: tuple
    tags: int
    lower: int
    visited: int
    barriers: tuple


def price(levels, marked):
    return 1+sum((1 << v)-1 for v in Counter(levels[i] for i in marked).values())


def optimize(n, edges, marked, deadline, budget=200):
    """Topological jobs 0..n-1. OverflowError means search budget exhausted."""
    if deadline <= 0 or n < 0 or budget < 1:
        raise ValueError("invalid size or budget")
    marked = sorted(set(marked))
    if any(not 0 <= i < n for i in marked):
        raise ValueError("unknown marked job")
    pred = [set() for _ in range(n)]
    for i, j in edges:
        if not 0 <= i < j < n:
            raise ValueError("expected topological edges")
        pred[j].add(i)
    h = min(deadline, max(n, 1))

    def windows(lo, hi):
        for j in range(n):
            for i in pred[j]:
                lo[j] = max(lo[j], lo[i]+1)
        for j in reversed(range(n)):
            for i in pred[j]:
                hi[i] = min(hi[i], hi[j]-1)
        return all(x <= y for x, y in zip(lo, hi))

    def relax(lo, hi):
        # Each matched slot adds its marginal cost. _match preserves
        # matched left vertices across all later augmentations.
        # Enough slots to realize the earliest-time placement.
        copies = max(Counter(lo[i] for i in marked).values(), default=0)
        left = ((k, t) for k in range(copies) for t in range(h))
        right = sorted(marked, key=lambda i: (hi[i], i))
        pairs = _match(left, right, lambda s, i: lo[i] <= s[1] <= hi[i])
        if len(pairs) != len(marked):
            raise AssertionError("missing assignment")
        return {i: t for (_, t), i in pairs}

    best = lower = None
    visited = 0

    def search(lo, hi):
        nonlocal best, lower, visited
        if not windows(lo, hi):
            return
        visited += 1
        if visited > budget:
            raise OverflowError("schedule node budget")
        proposed = relax(lo, hi)
        bound = price(proposed, marked)
        if lower is None:
            lower = bound
        if best is not None and best[0] <= bound:
            return
        levels = lo.copy()
        source = [None]*n
        failure = None
        for j in range(n):
            for i in sorted(pred[j]):
                if levels[i]+1 > levels[j]:
                    levels[j] = levels[i]+1
                    source[j] = source[i]
            if j in proposed:
                if proposed[j] >= levels[j]:
                    levels[j] = proposed[j]
                    source[j] = j
                elif failure is None:
                    i = source[j]
                    failure = i, j, levels[j]-proposed[i]
        candidate = price(levels, marked), tuple(levels)
        best = min(best, candidate) if best is not None else candidate
        if best[0] == bound:
            return
        i, j, lag = failure
        cut = (proposed[i]+proposed[j]-lag)//2
        other_hi = hi.copy()
        other_hi[i] = cut
        search(lo.copy(), other_hi)
        if best[0] > bound:
            other_lo = lo.copy()
            other_lo[j] = cut+1+lag
            search(other_lo, hi.copy())

    search([0]*n, [h-1]*n)
    if best is None:
        raise ValueError("infeasible deadline")
    value, levels = best
    groups = {}
    for i in marked:
        groups.setdefault(levels[i], []).append(i)
    layers = [groups[t] for t in sorted(groups)]
    barriers = tuple((i, j) for a, b in zip(layers, layers[1:]) for i in a for j in b)
    return Schedule(levels, value, lower, visited, barriers)
