"""Undo local serialization without restoring foreign covers."""
from collections import defaultdict
from typing import NamedTuple

from consider import generators
from flexible import extend
from progress import _bits
from rechain import chain
from residuals import upsets


class Result(NamedTuple):
    order: tuple
    height: int
    loss: int
    states: int
    options: int
    exact: bool


def relax(down, owners, seq, limit=20000, budget=1000000):
    base = tuple(down)
    r = chain(base, owners, seq)
    keep = set(r.foreign)
    starts = ends = 0
    masks = defaultdict(int)
    parents = [[] for j in seq]
    for i, j in keep:
        starts |= 1 << i
        ends |= 1 << j
    for i, t in enumerate(owners):
        masks[t] |= 1 << i
    demands = []
    for i, j in generators(base):
        parents[j].append(i)
        if owners[i] != owners[j] and (i, j) not in keep:
            demands.append((i, j))
    full_up = upsets(r.order)
    initial = sum(v.bit_count() for v in base)
    seen = set()
    options = 0

    def score(q, edges):
        lengths = [0]*len(base)
        for i, j in edges:
            parents[j].append(i)
        for j in seq:
            lengths[j] = 1+max((lengths[i] for i in parents[j]), default=0)
        for i, j in edges:
            parents[j].pop()
        return max(lengths, default=0), sum(x.bit_count() for x in q)-initial

    best = score(r.order, r.local)
    result = r.order

    def visit(q, up, edges):
        nonlocal best, result, options
        if q in seen:
            return
        if len(seen) >= limit:
            raise OverflowError("states")
        seen.add(q)
        now = score(q, edges)
        if now >= best:
            return
        choice = None
        for u, v in demands:
            if up[u] & q[v] != (1 << u | 1 << v):
                continue
            # Remove u<v, still a cover. Both a forward and a backward cut.
            interval = full_up[u] & r.order[v]
            from_u = up[u] & ~(1 << v)
            to_v = q[v] & ~(1 << u)
            left = []
            right = []
            for i in _bits(interval & (ends | 1 << u)):
                for j in _bits((starts | 1 << v) & interval & full_up[i]
                               & masks[owners[i]] & ~up[i]):
                    options += 1
                    if options > budget:
                        raise OverflowError("options")
                    if from_u >> i & 1 and not from_u >> j & 1:
                        left.append((i, j))
                    if to_v >> j & 1 and not to_v >> i & 1:
                        right.append((i, j))
            assert left and right
            for cut in (left, right):
                if choice is None or len(cut) < len(choice):
                    choice = cut
            if len(choice) == 1:
                break
        if choice is None:
            best, result = now, q
            return
        children = [(extend(q, i, j), (i, j)) for i, j in choice]
        for child, edge in sorted(children, key=lambda t: sum(x.bit_count() for x in t[0])):
            i, j = edge
            reach = tuple(x | up[j] if q[i] >> h & 1 else x for h, x in enumerate(up))
            visit(child, reach, edges+(edge,))

    try:
        visit(base, upsets(base), ())
    except OverflowError:
        return Result(result, *best, len(seen), options, False)
    return Result(result, *best, len(seen), options, True)
