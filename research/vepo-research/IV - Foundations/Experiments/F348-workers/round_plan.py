"""Batch a two-success verification tree on a finite worker pool. See ROUND_PLAN.md."""

from dataclasses import dataclass
from fractions import Fraction
from heapq import heapify, heappop, heappush

from pair_gate import optimize


@dataclass(frozen=True)
class Schedule:
    parent: tuple[int | None, ...]
    batches: tuple[tuple[int, ...], ...]
    risk: Fraction
    optimal_sequential_risk: Fraction
    original_rounds: int
    depth_counts: tuple[int, ...]


def _levels(parent):
    children = [[] for _ in parent]
    root = parent.index(None)
    for i, p in enumerate(parent):
        if p is not None:
            children[p].append(i)
    depth = [0] * len(parent)
    order = [root]
    for i in order:
        for j in children[i]:
            depth[j] = depth[i] + 1
            order.append(j)
    if len(order) != len(parent):
        raise AssertionError("invalid parent pointers")
    return order, depth, [len(x) for x in children]


def _profile(depth, workers):
    # counts[d-1] counts all vertices at depth at least d.
    counts = [0] * max(depth)
    for d in depth:
        if d:
            counts[d - 1] += 1
    for j in range(len(counts) - 1, 0, -1):
        counts[j - 1] += counts[j]
    rounds = max(j + (v + workers - 1) // workers for j, v in enumerate(counts))
    return rounds, tuple(counts)


def _batches(parent, depth, remaining, workers):
    ready = [(-depth[i], i) for i, count in enumerate(remaining) if not count]
    heapify(ready)
    while ready:
        group = tuple(heappop(ready)[1] for _ in range(min(workers, len(ready))))
        yield group
        for i in group:
            p = parent[i]
            remaining[p] -= 1
            if remaining[p] == 0 and parent[p] is not None:
                heappush(ready, (-depth[p], p))


def _repair(parent, order, depth, workers, limit, mass, degree):
    root = order[0]
    n = len(order)
    if limit == 1:
        return tuple(None if i == root else root for i in range(n))

    # A failed schedule with enough slots necessarily has at least two workers.
    slack = limit * workers - n + 1
    height = 1 + slack // (workers - 1)
    if height < 6:
        hub = min(order[1:], key=degree.__getitem__)
        # Make enough children of the root for the last round.
        need = max(0, n - 1 - (limit - 1) * workers - 1)
        others = sorted((i for i in order[1:] if i != hub), key=lambda i: mass(root, i))
        out = [hub] * n
        out[root] = None
        out[hub] = root
        for i in others[:need]:
            out[i] = root
        return tuple(out)

    q = height // 3
    hub = min(order[q:], key=degree.__getitem__)
    out = list(parent)
    out[hub] = min(order[:q], key=lambda i: mass(hub, i))
    cost = [0] * q
    for i in order[q:]:
        if i != hub:
            cost[depth[i] % q] += mass(hub, i)
    residue = min(range(q), key=cost.__getitem__)
    for i in order[q:]:
        if i != hub and depth[i] % q == residue:
            out[i] = hub
    return tuple(out)


def schedule(width, counts, *, workers, limit):
    """Fit an empirical pair gate to the available slots, repairing if necessary."""
    if type(workers) is not int or not 1 <= workers <= 4096:
        raise ValueError("expected 1..4096 workers")
    if type(limit) is not int or not 1 <= limit <= 4096:
        raise ValueError("expected 1..4096 rounds")
    if type(width) is not int or not 2 <= width <= 4096:
        raise ValueError("expected width in 2..4096")
    if workers * limit < width - 1:
        raise ValueError("too few slots for width minus one probes")
    base = optimize(width, counts)
    parent = base.parent
    order, depth, remaining = _levels(parent)
    original, profile = _profile(depth, workers)
    risk = base.risk
    if original > limit:
        weights = {}
        degree = [0] * width
        total = 0
        for row, count in counts:
            total += count
            if row.bit_count() == 2:
                i = (row & -row).bit_length() - 1
                j = row.bit_length() - 1
                weights[i, j] = weights.get((i, j), 0) + count
                degree[i] += count
                degree[j] += count

        def mass(i, j):
            return weights.get((min(i, j), max(i, j)), 0)

        parent = _repair(parent, order, depth, workers, limit, mass, degree)
        # The root is unchanged. Only pair mass can change.
        change = sum(mass(i, p) - mass(i, base.parent[i])
                     for i, p in enumerate(parent) if p is not None)
        risk += Fraction(change, total)
        if base.fixed_risk <= risk:
            # A fixed omission needs no feedback and can change the root.
            i = base.fixed_index
            parent = tuple(None if j == i else i for j in range(width))
            risk = base.fixed_risk
        order, depth, remaining = _levels(parent)
        _, profile = _profile(depth, workers)
    batches = tuple(_batches(parent, depth, remaining, workers))
    if len(batches) > limit:
        raise AssertionError("repair did not meet the round limit")
    return Schedule(parent, batches, risk, base.risk, original, profile)
