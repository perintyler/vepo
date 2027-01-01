"""Optimal public signatures across a precedence-respecting two-team cut."""
from progress import _bits


def family(rows, budget=100000):
    """Enumerate distinct unions of arbitrary subsets of a list of masks."""
    states = {0}
    calls = 0
    for row in sorted(set(rows), key=int.bit_count, reverse=True):
        if row in states:
            continue
        calls += len(states)
        if calls > budget:
            raise OverflowError("union budget")
        states.update({s | row for s in states})
    return states, calls


def signatures(down, first, budget=100000):
    if first < 0 or first >> len(down) or any(down[i] & ~first for i in _bits(first)):
        raise ValueError("first team must be an ideal")
    return family((x & first for i, x in enumerate(down) if not first >> i & 1), budget)


def optimize(down, limit=10000, budget=100000):
    """Exact minimum peak then sum over topological orders, exponential worst case."""
    full = (1 << len(down))-1
    row = {0: 1}
    counts = {0: 1}
    edges = {}
    for _ in down:
        nxt = {}
        for s, peak in row.items():
            edges[s] = []
            for j in _bits(full ^ s):
                t = s | (1 << j)
                if down[j] & ~t:
                    continue
                edges[s].append((j, t))
                if t not in counts:
                    if len(counts) >= limit:
                        raise OverflowError("ideal budget")
                    family_t, calls = signatures(down, t, budget)
                    budget -= calls
                    counts[t] = len(family_t)
                best = max(peak, counts[t])
                nxt[t] = min(best, nxt.get(t, best))
        row = nxt
    optimum = row[full]
    paths = {0: (1, ())}
    for s, arcs in edges.items():
        if s in paths:
            cost, seq = paths[s]
            for j, t in arcs:
                if counts[t] <= optimum:
                    key = cost+counts[t], seq+(j,)
                    if t not in paths or key < paths[t]:
                        paths[t] = key
    return optimum, *paths[full]


class Cut:
    """Represent the exact two projected masks and their public closure signature."""
    def __init__(self, down, first, budget=100000):
        states, _ = signatures(down, first, budget)
        self.down = down
        self.first = first
        self.values = sorted(states)
        self.labels = {s: i for i, s in enumerate(self.values)}

    def encode(self, ideal):
        if ideal < 0 or ideal >> len(self.down) or any(
                self.down[i] & ~ideal for i in _bits(ideal)):
            raise ValueError("expected ideal")
        second = ideal & ~self.first
        value = 0
        for i in _bits(second):
            value |= self.down[i]
        return self.labels[value & self.first], ideal & self.first, second

    def merge(self, x, y):
        i, a, b = x
        j, c, d = y
        return self.labels[self.values[i] | self.values[j]], a | c, b | d
