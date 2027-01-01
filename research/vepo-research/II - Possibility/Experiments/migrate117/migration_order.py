"""Bound the peak number of novel spelling lookups in a file migration."""

from collections import Counter
from functools import reduce
from operator import and_

from migration_check import masks
from products import bits


class Budget(Counter):
    def charge(self, key, n):
        self[key] += n
        self["work"] += n
        if self["work"] > 40_000_000:
            raise OverflowError("migration work budget")


def common(new):
    """Try the cluster of wide new masks beyond the largest width gap."""
    sizes = sorted({0} | {m.bit_count() for m in new})
    if len(sizes) < 2:
        return 0
    _, width = max((y-x, y) for x, y in zip(sizes, sizes[1:]))
    return reduce(and_, (m for m in new if m.bit_count() >= width))


class Scheduler:
    def __init__(self, paths, old, new, budget):
        masks(paths, old, new)
        self.paths = paths
        self.old = old
        self.new = new
        self.charge = budget.charge
        self.universe = (1 << len(paths))-1
        self.start = Counter(a for a in old if a)
        self.finish = Counter(b for b in new if b)
        self.varying = self.start.total()

    def cost(self, x):
        self.charge("scores", len(self.start)+len(self.finish))
        return (self.varying - sum(w for m, w in self.start.items() if not x & m)
                - sum(w for m, w in self.finish.items() if not m & ~x))

    def delta(self, x, reverse):
        """Changes in cost when adding one digit in the chosen direction."""
        lose, gain = self.start, self.finish
        if reverse:
            lose, gain = gain, lose
        scores = {b: 0 for b in bits(self.universe ^ x)}
        self.charge("deltas", len(lose)+len(gain)+len(scores))
        for m, weight in lose.items():
            if not m & x:
                self.charge("deltas", m.bit_count())
                for b in bits(m):
                    scores[b] += weight
        for m, weight in gain.items():
            last = m & ~x
            if last and not last & (last-1):
                scores[last] -= weight
        return scores

    def extend(self, start, reverse):
        x = self.universe ^ start if reverse else start
        path = [start]
        while x != self.universe:
            scores = self.delta(x, reverse)
            x |= min(scores, key=lambda b: (scores[b], b))
            path.append(self.universe ^ x if reverse else x)
        return path

    def through(self, x):
        path = self.extend(x, True)[::-1] + self.extend(x, False)[1:]
        return path, [self.cost(y) for y in path]

    def forced(self, core, last):
        self.charge("cuts", len(self.old))
        return sum(bool(a & (core ^ last) and b & last) for a, b in zip(self.old, self.new))

    def pack(self, core, last):
        """Find disjoint two-root paths between forced sides of the cut."""
        left, right = [], []
        self.charge("cuts", len(self.old))
        for i, (a, b) in enumerate(zip(self.old, self.new)):
            if a & (core ^ last):
                if not b & last and b & ~core:
                    left.append((i, b & ~core))
            elif b & last and a & ~core:
                right.append((i, a & ~core))
        pairs = []
        used = set()
        for i, a in left:
            for j, b in right:
                self.charge("cuts", 1)
                if a & b and j not in used:
                    pairs.append([i, j])
                    used.add(j)
                    break
        return pairs

    def solve(self):
        core = common(self.new)
        path, costs = self.through(self.universe)
        peak = max(costs)
        lower = peak if core else 0
        proof = {}
        cells = len(path)
        probes = sorted((self.forced(core, b), b) for b in bits(core))
        for direct, last in probes:
            if direct >= peak:
                break
            pairs = self.pack(core, last)
            cells += len(pairs)
            if cells > 1_000_000:
                raise OverflowError("certificate size")
            proof[str(last.bit_length())] = pairs
            bound = direct + len(pairs)
            lower = min(lower, bound)
            if bound < peak:
                x = core ^ last
                scores = self.delta(x, False)
                extra = min((b for b in scores if b != last),
                            key=lambda b: (scores[b], b), default=None)
                if extra and scores[extra] < 0:
                    x |= extra
                trial, curve = self.through(x)
                if max(curve) < peak:
                    path, costs, peak = trial, curve, max(curve)
        order = [self.paths[(x ^ y).bit_length()-1] for x, y in zip(path, path[1:])]
        return dict(order=order, misses=costs, lower=lower, upper=peak, core=core, pairs=proof)
