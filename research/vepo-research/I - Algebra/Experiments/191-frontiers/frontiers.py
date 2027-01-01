"""Exact independent-register bisection by monochromatic clique counts."""
from dataclasses import dataclass
from functools import lru_cache

from progress import _bits


def layout(graph):
    left = (1 << len(graph))-1
    active = 0
    order = []
    while left:
        def score(i):
            rest = left ^ (1 << i)
            size = sum(bool(graph[j] & rest) for j in _bits(active | (1 << i)))
            return size, -(graph[i] & active).bit_count(), (graph[i] & rest).bit_count()
        i = min(_bits(left), key=score)
        left ^= 1 << i
        active = sum(1 << j for j in _bits(active | (1 << i)) if graph[j] & left)
        order.append(i)
    return order


@dataclass(frozen=True)
class Split:
    costs: tuple
    left: int
    width: int
    steps: int
    curve: tuple


def solve(graph, order=None, *, total=False, cap=None, budget=2_000_000):
    """Minimize max register size, or its sum for total=True. None means no fit."""
    n = len(graph)
    for i, mask in enumerate(graph):
        if (mask < 0 or mask >> n or mask >> i & 1
                or any(not graph[j] >> i & 1 for j in _bits(mask))):
            raise ValueError("expected simple graph")
    order = layout(graph) if order is None else list(order)
    if sorted(order) != list(range(n)):
        raise ValueError("expected vertex permutation")

    @lru_cache(None)
    def count(s):
        if not s:
            return 1
        b = s & -s
        t = s ^ b
        return count(t)+count(graph[b.bit_length()-1] & t)

    # Per frontier coloring, keep left cost -> (right cost, left witness).
    table = {0: {1: (1, 0)}}
    active = steps = width = 0
    remaining = (1 << n)-1
    if cap is not None and cap < 1:
        return None
    for i in order:
        b = 1 << i
        remaining ^= b
        new = sum(1 << j for j in _bits(active | b) if graph[j] & remaining)
        width = max(width, new.bit_count())
        buckets = {}
        for color, states in table.items():
            delta = count(graph[i] & color), count(graph[i] & (active ^ color))
            for x, (y, left) in states.items():
                for a, c, witness in ((x+delta[0], y, left | b), (x, y+delta[1], left)):
                    steps += 1
                    if steps > budget:
                        raise OverflowError("transition budget")
                    if cap is not None and (max(a, c) > cap or a+c+remaining.bit_count() > 2*cap):
                        continue
                    out = buckets.setdefault(witness & new, {})
                    if a not in out or c < out[a][0]:
                        out[a] = c, witness
        if not buckets:
            return None
        table = {}
        for color, states in buckets.items():
            if total and cap is None:
                a = min(states, key=lambda k: k+states[k][0])
                table[color] = {a: states[a]}
                continue
            best = None
            keep = {}
            for a in sorted(states):
                if best is None or states[a][0] < best:
                    best = states[a][0]
                    keep[a] = states[a]
            table[color] = keep
        active = new
    score = (lambda a, c: a+c) if total else max
    x = min(table[0], key=lambda a: score(a, table[0][a][0]))
    y, left = table[0][x]
    curve = tuple((a, c, mask) for a, (c, mask) in table[0].items())
    return Split((x, y), left, width, steps, curve)
