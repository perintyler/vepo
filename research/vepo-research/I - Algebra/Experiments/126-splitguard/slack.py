"""Exact phase batching by branching on ideals and pricing three binary cuts."""

from collections import Counter
from dataclasses import dataclass

from lattice import _cut, _reachable


@dataclass(frozen=True)
class Solution:
    price: int
    phases: tuple
    visits: int
    pruned: int
    closures: int
    root_bound: int


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask -= bit


def splitguard(costs, pairs, limit=None):
    """Ordered triples (i,j,w) require i<j and x_i<=x_j, charging w on <.

    Costs are integer rows indexed by 3 or 4 phases. A search limit in
    visited nodes raises OverflowError rather than certifying an incumbent.
    """
    rows = tuple(map(tuple, costs))
    edges = tuple(pairs)
    n = len(rows)
    h = len(rows[0]) if n else 3
    if h not in (3, 4) or any(len(row) != h or any(type(v) is not int for v in row)
                             for row in rows):
        raise ValueError("expected three or four integer costs per job")
    for i, j, w in edges:
        if (any(type(v) is not int for v in (i, j, w))
                or not 0 <= i < j < n or w < 0):
            raise ValueError("expected topological indices and nonnegative weights")

    pred = [1 << i for i in range(n)]
    succ = pred.copy()
    for i, j, _ in sorted(edges):
        pred[j] |= pred[i]
    for i, j, _ in sorted(edges, reverse=True):
        succ[i] |= succ[j]
    mid = h-2
    full = (1 << n)-1
    local = [(min(c[:mid]), min(c[mid:])) for c in rows]
    visits = pruned = closures = 0

    def closure(left, right):
        nonlocal closures
        closures += 1
        # At fixed vertices a bit indexes a phase. Else it indexes a group.
        kind = [0 if left >> i & 1 else 2 if right >> i & 1 else 1 for i in range(n)]
        choices = [((c[0], c[mid-1]), local[i], c[mid:])[kind[i]]
                   for i, c in enumerate(rows)]
        gain = Counter({(i,): a-b for i, (a, b) in enumerate(choices)})
        base = sum(a for a, b in choices)
        required = []
        for i, j, w in edges:
            a, b = kind[i], kind[j]
            if a == b:
                required.append(((i,), (j,)))
                if a != 0 or mid > 1:
                    gain[i,] += w
                    gain[j,] -= w
            elif (a, b) == (0, 2):
                base += w
            elif (a, b) == (0, 1):
                gain[j,] -= w
            elif (a, b) == (1, 2):
                base += w
                gain[i,] += w
            else:
                raise AssertionError("bad ideal")
        reachable = _reachable(_cut(required, gain), True)
        price = base-sum(v for k, v in gain.items() if k in reachable)
        high = sum(1 << i for i in range(n) if (i,) in reachable)
        labels = tuple((0, mid-1)[high >> i & 1] if kind[i] == 0
                       else mid+(high >> i & 1) for i in range(n))
        return price, high, labels

    best = sum(c[0] for c in rows)
    winner = (0,)*n
    stack = [(0, 0)]
    while stack:
        visits += 1
        if limit is not None and visits > limit:
            raise OverflowError((visits, pruned, closures, best))
        left, right = stack.pop()
        free = full ^ (left | right)
        bound, high, x = closure(left, right)
        if visits == 1:
            root = bound
        if bound >= best:
            pruned += 1
            continue
        value = bound
        if free:
            value, _, x = closure(left | (free & ~high), right | (free & high))
        if value < best:
            best, winner = value, x
        if bound == best:
            continue
        slack = Counter()
        for u, v, w in edges:
            if x[u] != x[v] and (x[u] < mid) == (x[v] < mid):
                slack[u] += w
                slack[v] += w
        i = max(_bits(free), key=lambda j: (
            slack[j], (pred[j] & free).bit_count() * (succ[j] & free).bit_count()))
        low_child = (left | pred[i], right)
        high_child = (left, right | succ[i])
        stack.extend((low_child, high_child) if high >> i & 1
                     else (high_child, low_child))
    return Solution(best, winner, visits, pruned, closures, root)
