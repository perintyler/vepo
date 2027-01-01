"""Peak-optimal topological scan with a cut certificate."""
from heapq import heappop, heappush
from typing import NamedTuple

from progress import _bits


class Result(NamedTuple):
    peak: int
    order: tuple
    inside: frozenset
    discovered: int
    updates: int


def upsets(down):
    up = [0]*len(down)
    for i, x in enumerate(down):
        for j in _bits(x):
            up[j] |= 1 << i
    return up


def advance(up, states, j):
    """Input states are forbidden masks outside prefix. Job j must be ready."""
    b = 1 << j
    extra = up[j] & ~b
    out = {x for x in states if not x & b}
    out.update((x & ~b) | extra for x in states)
    return frozenset(out)


def search(down, limit=50000, budget=2000000):
    """Optimize peak only. Isolated jobs go first."""
    up = upsets(down)
    full = (1 << len(down))-1
    start = sum(1 << i for i, x in enumerate(down) if up[i] == x == 1 << i)
    ready = sum(1 << i for i, x in enumerate(down) if x == 1 << i) & ~start
    heap = [(1, 0, start, ready, frozenset([0]))]
    best = {start: 1}
    parent = {}
    calls = 0
    while heap:
        peak, depth, s, free, states = heappop(heap)
        if s == full:
            reverse = []
            while s != start:
                p = parent[s]
                reverse.append((s ^ p).bit_length()-1)
                s = p
            order = tuple(_bits(start))+tuple(reversed(reverse))
            inside = frozenset(x for x, price in best.items() if price < peak)
            return Result(peak, order, inside, len(best), calls)
        for j in _bits(free):
            t = s | (1 << j)
            if t in best:
                continue
            calls += len(states)
            if len(best) >= limit or calls > budget:
                raise OverflowError("schedule budget")
            target = advance(up, states, j)
            parent[t] = s
            best[t] = max(peak, len(target))
            candidates = free ^ (1 << j)
            for i in _bits(up[j] & ~t & ~candidates):
                if not down[i] & ~(t | (1 << i)):
                    candidates |= 1 << i
            heappush(heap, (best[t], depth-1, t, candidates, target))
    raise ValueError("no topological order")


def check(down, certificate, budget=3000000):
    """Verify path and separating cut by predecessor unions, without the search."""
    from cutrank import signatures

    peak, order, inside, _, _ = certificate
    full = (1 << len(down))-1
    if sorted(order) != list(range(len(down))) or peak < 1:
        raise ValueError("invalid permutation or peak")
    calls = 0

    def price(s):
        nonlocal calls
        states, extra = signatures(down, s, budget-calls)
        calls += extra
        return len(states)

    s = 0
    for i in order:
        s |= 1 << i
        if down[i] & ~s or price(s) > peak:
            raise ValueError("broken upper bound")
    if peak == 1:
        return 0, calls
    start = 0
    for i in range(len(down)):
        if down[i] == 1 << i and sum(x >> i & 1 for x in down) == 1:
            start |= 1 << i
    if start not in inside or full in inside:
        raise ValueError("bad endpoints")
    boundary = set()
    for s in inside:
        if s < 0 or s & ~full or start & ~s:
            raise ValueError("invalid cut vertex")
        for i, lo in enumerate(down):
            if s >> i & 1:
                if lo & ~s:
                    raise ValueError("nonideal cut vertex")
            elif not lo & ~(s | (1 << i)):
                t = s | (1 << i)
                if t not in inside:
                    boundary.add(t)
    for t in boundary:
        if price(t) < peak:
            raise ValueError("cheap escape from cut")
    return len(boundary), calls
