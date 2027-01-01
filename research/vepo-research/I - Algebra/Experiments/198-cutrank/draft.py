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
    row = {0: (1, 1, ())}
    counts = {0: 1}
    for _ in down:
        nxt = {}
        for s, (peak, total, seq) in row.items():
            for j in _bits(full ^ s):
                t = s | (1 << j)
                if down[j] & ~t:
                    continue
                if t not in counts:
                    if len(counts) >= limit:
                        raise OverflowError("ideal budget")
                    family_t, calls = signatures(down, t, budget)
                    budget -= calls
                    counts[t] = len(family_t)
                size = counts[t]
                key = max(peak, size), total+size, seq+(j,)
                if t not in nxt or key < nxt[t]:
                    nxt[t] = key
        row = nxt
    return row[full]
