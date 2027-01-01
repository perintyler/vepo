"""Pareto-optimal ancestry routes with exact support and unit parallel height."""
from typing import NamedTuple

from progress import _bits


class State(NamedTuple):
    missing: int
    cost: int
    height: int
    profile: tuple
    path: tuple

    def dominates(self, other):
        return (self.cost <= other.cost and self.height <= other.height
                and not self.missing & ~other.missing
                and len(self.profile) <= len(other.profile)
                and all(not a & ~b for a, b in zip(self.profile, other.profile)))


def frontier(parents, masks, target, limit=100000, comparisons=1000000):
    """Require exactly target touched. Each route edge costs its mask size."""
    if target < 0:
        raise ValueError("negative support")
    n = len(parents)
    out = {i: [] for i in range(-1, n)}
    keys = []
    index = {}
    for j, row in enumerate(parents):
        for i in row:
            x = masks[i, j]
            if x < 0 or not -1 <= i < j:
                raise ValueError("bad edge")
            if x & ~target:
                continue
            e = len(keys)
            keys.append(x)
            out[i].append((j, e))
            for f in _bits(x):
                index[f] = index.get(f, 0) | (1 << e)
    overlap = []
    for x in keys:
        hits = 0
        for f in _bits(x):
            hits |= index[f]
        overlap.append(hits)
    live = {n-1: 0}
    may = {n-1: 0}
    must = {n-1: 0}
    for i in reversed(range(-1, n-1)):
        children = [(j, e) for j, e in out[i] if j in live]
        if children:
            live[i] = may[i] = 0
            must[i] = target
            for j, e in children:
                live[i] |= live[j] | (1 << e)
                may[i] |= may[j] | keys[e]
                must[i] &= must[j] | keys[e]
    if -1 not in live or target & ~may[-1]:
        return [], 0, 0, 0
    pending = {-1: [State(target & ~must[-1], 0, 0, (), ())]}
    moves = tests = peak = 0
    for i in range(-1, n-1):
        for s in pending.pop(i, []):
            for j, e in out[i]:
                if j not in live:
                    continue
                moves += 1
                if moves > limit:
                    raise OverflowError("transitions")
                missing = s.missing & ~(keys[e] | must[j])
                if missing & ~may[j]:
                    continue
                rank = 1+sum(x >> e & 1 for x in s.profile)
                profile = list(s.profile)
                if rank > len(profile):
                    profile.append(0)
                for h in range(len(profile)):
                    profile[h] = (profile[h] | (overlap[e] if h < rank else 0)) & live[j]
                while profile and not profile[-1]:
                    profile.pop()
                z = State(missing, s.cost+keys[e].bit_count(), max(s.height, rank),
                          tuple(profile), s.path+(j,))
                row = pending.setdefault(j, [])
                tests += 2*len(row)
                if tests > comparisons:
                    raise OverflowError("dominance allowance")
                if any(t.dominates(z) for t in row):
                    continue
                row[:] = [t for t in row if not z.dominates(t)]
                row.append(z)
                peak = max(peak, len(row))
    return sorted(pending.get(n-1, [])), moves, tests, peak
