"""Minimum union-compatible recovery labels, including read-only introductions."""

from dataclasses import dataclass

from guards import Plan, compose
from library import _flat, continuation
from progress import _bits


@dataclass(frozen=True)
class Completion:
    rows: tuple
    labels: tuple
    nodes: int


def complete(required, allowed, budget=50_000):
    """Enumerate small partial Boolean matrices. Return optimal row-union family."""
    lo, hi = tuple(required), tuple(allowed)
    if len(lo) != len(hi) or any(a < 0 or b < 0 or a & ~b for a, b in zip(lo, hi)):
        raise ValueError("invalid row bounds")
    if not any(lo):
        return Completion((0,)*len(lo), (0,), 0)
    common = 0
    for a in lo:
        common |= a
    if all(not (common & ~b) for a, b in zip(lo, hi) if a):
        return Completion(tuple(common if a else 0 for a in lo), (0, common), 0)

    best = None
    nodes = 0
    stack = [(0, {0}, ())]
    pending = 1
    while stack:
        j, labels, rows = stack.pop()
        pending -= len(labels) + j
        if j == len(lo):
            if best is None or len(labels) < len(best[0]):
                best = labels, rows
            continue
        extra = free = hi[j] ^ lo[j]
        while True:
            nodes += 1
            if nodes > budget:
                raise OverflowError("completion budget")
            row = lo[j] | extra
            closed = labels | {v | row for v in labels}
            if len(closed) > budget:
                raise OverflowError("label budget")
            if best is None or len(closed) < len(best[0]):
                pending += len(closed) + j + 1
                if pending > 4*budget:
                    raise OverflowError("pending storage budget")
                stack.append((j+1, closed, rows+(row,)))
            if not extra:
                break
            extra = (extra-1) & free
    return Completion(best[1], tuple(sorted(best[0])), nodes)


class Recovery:
    """Topological flat exact jobs. Merge tags by union of their decoded masks."""
    def __init__(self, jobs, edges=(), budget=50_000):
        jobs = tuple(jobs)
        down = [1 << i for i in range(len(jobs))]
        for i, j in edges:
            if not 0 <= i < j < len(jobs):
                raise ValueError("expected forward dependencies")
            down[j] |= 1 << i
        first, last, changed = {}, {}, {}
        target = Plan()
        for i, job in enumerate(jobs):
            for k in _flat(job):
                first.setdefault(k, i)
                if k in last:
                    down[i] |= 1 << last[k]
                last[k] = i
            for k, _ in job.updates():
                changed.setdefault(k, i)
            for j in _bits(down[i] ^ (1 << i)):
                down[i] |= down[j]
            target = compose(target, job)
            if target is None:
                raise ValueError("inconsistent guards")
        if _flat(target) != set(first):
            raise ValueError("requires globally incomparable roots")
        need = [0]*len(jobs)
        columns = 0
        for k, b in changed.items():
            need[b] |= 1 << first[k]
            columns |= 1 << first[k]
        self.jobs = tuple(i for i, v in enumerate(need) if v)
        lo, hi = [], []
        for b in self.jobs:
            forced = 0
            for j in _bits(down[b]):
                for a in _bits(need[j]):
                    forced |= down[a] & columns
            lo.append(forced)
            hi.append(down[b] & columns)
        self.code = complete(lo, hi, budget)
        self.down = tuple(down)
        self.first = first
        self.target = target
        self.rank = {v: i for i, v in enumerate(self.code.labels)}

    def tag(self, ideal):
        if ideal < 0 or ideal >> len(self.down) or any(
                self.down[i] & ~ideal for i in _bits(ideal)):
            raise ValueError("invalid progress")
        label = 0
        for b, row in zip(self.jobs, self.code.rows):
            if ideal >> b & 1:
                label |= row
        return self.rank[label]

    def mask(self, tag):
        if not 0 <= tag < len(self.rank):
            raise ValueError("unknown tag")
        return self.code.labels[tag]

    def merge(self, x, y):
        return self.rank[self.mask(x) | self.mask(y)]

    def repair(self, tag):
        mask = self.mask(tag)
        return continuation(self.target, {k for k, a in self.first.items() if mask >> a & 1})
