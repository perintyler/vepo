"""Exact offline scheduling of ranked inspection histories."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb

from replay import Replay


def _bits(mask):
    while mask:
        v = mask & -mask
        yield v
        mask ^= v


def cover(rows, *, limit=None, work=None):
    """Minimum subset meeting multicover rows (bitmask, count).

    Optional state limit raises OverflowError rather than returning a
    possibly suboptimal result. Intended for small residual problems.
    """
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError('expected a positive state limit')
    work = work if work is not None else Counter()
    calls = 0

    def reduce_rows(rows, paid):
        strongest = {}
        for mask, demand in rows:
            rest = demand - (mask & paid).bit_count()
            if rest > 0:
                key = mask & ~paid
                strongest[key] = max(strongest.get(key, 0), rest)
        return tuple(sorted(strongest.items()))

    @cache
    def solve(state):
        nonlocal calls
        calls += 1
        if limit is not None and calls > limit:
            raise OverflowError('state limit')
        work['states'] += 1
        if not state:
            return 0
        mask, demand = min(state, key=lambda row: comb(row[0].bit_count(), row[1]))
        optimum = None
        for chosen in combinations(_bits(mask), demand):
            work['branches'] += 1
            paid = sum(chosen)
            result = paid | solve(reduce_rows(state, paid))
            if optimum is None or result.bit_count() < optimum.bit_count():
                optimum = result
                if optimum.bit_count() == max(d for _, d in state):
                    break
        return optimum

    checked = []
    forced = 0
    for mask, d in rows:
        if (type(mask) is not int or mask < 0 or type(d) is not int
                or not 0 <= d <= mask.bit_count()):
            raise ValueError('invalid multicover row')
        if d == mask.bit_count():
            forced |= mask
        checked.append((mask, d))
    reduced = reduce_rows(checked, forced)
    work.update(rows=len(checked), reduced=len(reduced), forced=forced.bit_count())
    return forced | solve(reduced)


class History:
    """Compile obligations once. An identifier is a (start turn, test) pair."""

    def __init__(self, ranks, footprints, status, trace):
        sim = Replay(ranks, footprints, status)
        g = sim._game
        self._args = g.ranks, g._edges, tuple(g._status)
        self.trace = tuple(g._edge(e) for e in trace)
        if any(e and e not in g._edges for e in self.trace):
            raise ValueError('undeclared reset')
        self.ids = []
        self.rows = []
        live = {}
        initial = frozenset(i for i, v in enumerate(g._status) if v is None)
        for t, e in enumerate((initial,) + self.trace):
            for i in sorted(e):
                g._set(i, None)
                live[i] = 1 << len(self.ids)
                self.ids.append((t, i))
            for active, capacity in sim._constraints():
                if len(active) > capacity:
                    self.rows.append((sum(live[i] for i in active), len(active)-capacity))

    def realize(self, chosen):
        """Execute selected lifetime payments lazily. Return index tuples."""
        if type(chosen) is not int or chosen < 0 or chosen.bit_length() > len(self.ids):
            raise ValueError('invalid selection')
        if any((mask & chosen).bit_count() < d for mask, d in self.rows):
            raise ValueError('unmet demand')
        starts = [[] for _ in range(len(self.trace)+1)]
        for bit in _bits(chosen):
            t, i = self.ids[bit.bit_length()-1]
            starts[t].append(i)
        sim = Replay(*self._args)
        plan = []
        for t, e in enumerate(((),) + self.trace):
            if t:
                sim._reset(e)
            sim._paid.update(starts[t])
            plan.append(sim._settle(None))
        assert not sim.work['marked']
        return plan

    def optimum(self, **kwargs):
        selected = cover(self.rows, **kwargs)
        plan = self.realize(selected)
        assert sum(map(len, plan)) == selected.bit_count()
        return plan
