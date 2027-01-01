"""Exact two-batch validation of a target antichain on any host."""
from dataclasses import dataclass

from bulk import Bulk
from guards import _valid, prefixes

_NEVER = float('-inf')


@dataclass(frozen=True)
class Policy:
    cuts: tuple
    empty: int
    active: int | float

    @property
    def worst(self):
        return max(self.empty, self.active)

    def key(self):
        return len(self.cuts), self.empty, self.active


def _pareto(plans):
    table = {}
    for plan in plans:
        k, e, a = plan.key()
        if (k, e) not in table or table[k, e].active > a:
            table[k, e] = plan
    keep = []
    for (k, e), plan in sorted(table.items()):
        if not any(x.empty <= e and x.active <= plan.active for x in keep):
            keep.append(plan)
    return keep


def _combine(left, right):
    for x in left:
        for y in right:
            yield Policy(x.cuts + y.cuts, x.empty + y.empty,
                         max(x.active + y.worst, x.empty + y.active))


def _attach(path, children):
    for x in children:
        yield Policy(x.cuts, x.empty + 1, x.active)
        yield Policy((path,) + x.cuts, len(x.cuts) + 1,
                     1 + max(x.empty + 1, x.active))


def policies(paths):
    """Pareto costs (worst, empty) and one implementing cut set per point."""
    names = set(paths)
    children = {b'': set()}
    for path in names:
        _valid(path)
        parent = b''
        for p in (*prefixes(path), path):
            children.setdefault(parent, set()).add(p)
            parent = p
    if names & children.keys():
        raise ValueError("comparable paths")

    def solve(p):
        if p in names:
            return [Policy((), 1, _NEVER)]
        row = [Policy((), 0, _NEVER)]
        for child in sorted(children[p]):
            row = _pareto(_combine(row, solve(child)))
        return _pareto(_attach(p, row)) if p else row

    best = []
    for x in sorted(solve(b''), key=lambda x: (x.worst, x.empty, len(x.cuts))):
        if not best or x.empty < best[-1].empty:
            best.append(x)
    return tuple(best)


class TwoWave(Bulk):
    """Fused history with the least worst probes in at most two batches."""
    def __init__(self, support, outputs):
        self.names = frozenset(support)
        super().__init__(self.names, outputs)
        self.front = policies(self.names)
        self._above = {a for path in self.names for a in prefixes(path)}
        self._checks = tuple((p, tuple(prefixes(p))) for p in sorted(self._above | self.names))

    def validate(self, index, point=0):
        positive, zero = set(), set()
        cuts = self.front[point].cuts
        for p in cuts:
            (zero if index.check(index.counts[p] == 0) else positive).add(p)
        clear = {a for p in positive for a in prefixes(p)}
        answers = []
        for p, above in self._checks:
            if p in clear or p in zero or any(a in zero for a in above):
                continue
            if p in self._above:
                answers.append(index.leaf(p) is None)
            else:
                answers.append(index.check(index.counts[p] == 0))
        return all(answers), (len(cuts), len(answers))

    def valid(self, index, *, adaptive=True):
        if not adaptive:
            return super().valid(index, adaptive=False)
        return self.validate(index)[0]
