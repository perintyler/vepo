"""Simultaneous guard-work certificates across report budgets."""
from bisect import bisect_right
from dataclasses import dataclass
from math import prod

from persistent import Protocol
from progress import _bits


def factor(m, r):
    if not 0 <= r <= m or m < 1:
        raise ValueError("invalid residual")
    return (1 << (m-r)) + int(r > 0)


@dataclass(frozen=True)
class Point:
    labels: int
    work: int
    residuals: tuple
    sizes: tuple
    gain: int

    def encode(self, groups):
        """Groups must be in corresponding order and have the specified sizes."""
        groups = tuple(groups)
        if tuple(g.bit_count() for g in groups) != self.sizes:
            raise ValueError("different block sizes")
        keep = used = 0
        for g, r in zip(groups, self.residuals):
            if g <= 0 or g & used or g.bit_count() < r:
                raise ValueError("invalid group")
            used |= g
            keep |= sum(1 << i for i in list(_bits(g))[r:])
        code = Protocol(groups, keep, self.gain, 0)
        if code.size != self.labels:
            raise ValueError("incompatible radix product")
        return code


class Frontier:
    """Complete nondominated (label count, total work) pairs for ordered blocks."""
    def __init__(self, sizes, times, cap=50_000, budget=2_000_000):
        sizes, times = tuple(sizes), tuple(times)
        if (len(sizes) != len(times) or any(m < 1 for m in sizes)
                or any(t < 0 for t in times) or tuple(sorted(times)) != times
                or tuple(sorted(sizes, reverse=True)) != sizes):
            raise ValueError("expected descending sizes and ascending activation times")
        self.sizes = sizes
        self.times = times
        table = {1: (0, 0)}
        steps = 0
        peak = 1
        for m, t in zip(sizes, times):
            bucket = {}
            for states, (work, digits) in table.items():
                for r in range(m+1):
                    steps += 1
                    if steps > budget:
                        raise OverflowError("transition budget")
                    count = states * factor(m, r)
                    cost = work+t*r
                    if count not in bucket or cost < bucket[count][0]:
                        bucket[count] = cost, digits*(m+1)+r
                        if len(bucket) > cap:
                            raise OverflowError("state cap")
            peak = max(peak, len(bucket))
            table = {}
            best = None
            for states in sorted(bucket):
                if best is None or bucket[states][0] < best:
                    best = bucket[states][0]
                    table[states] = bucket[states]
        self.counts = tuple(table)
        self.table = table
        self.steps = steps
        self.peak = peak

    def at(self, labels):
        j = bisect_right(self.counts, labels)-1
        if j < 0:
            raise ValueError("insufficient labels")
        count = self.counts[j]
        work, digits = self.table[count]
        result = []
        for m in reversed(self.sizes):
            digits, r = divmod(digits, m+1)
            result.append(r)
        residuals = tuple(sorted(result, reverse=True))
        assert prod(factor(m, r) for m, r in zip(self.sizes, residuals)) == count
        assert sum(t*r for t, r in zip(self.times, residuals)) == work
        return Point(count, work, residuals, self.sizes,
                     sum(t*m for t, m in zip(self.times, self.sizes))-work)
