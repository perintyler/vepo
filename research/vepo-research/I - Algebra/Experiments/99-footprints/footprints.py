"""Exact small-footprint audit game with independent test invalidations."""

from collections import Counter
from functools import cache
from itertools import combinations


def _bits(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


class Footprints:
    """Solve small cases by finite recursion, optionally memoized.

    See FOOTPRINTS.md. A plan is a tuple of test indices to inspect now.
    None signals impossibility within a caller's current inspection limit.
    """

    def __init__(self, ranks, sets, budget, *, memoize=True, work=None):
        self.ranks = tuple(ranks)
        if any(type(r) is not int for r in self.ranks):
            raise ValueError('expected integer ranks')
        if type(budget) is not int or budget < 0:
            raise ValueError('invalid budget')
        self.budget = budget
        self.work = work if work is not None else Counter()
        edges = {self._mask(s) for s in sets}
        if any(x.bit_count() > budget for x in edges):
            raise ValueError('budget must cover one full invalidation')
        self.edges = tuple(sorted(edges))
        self._solve = cache(self._safe) if memoize else self._safe

    def _mask(self, items):
        m = 0
        for i in items:
            if type(i) is not int or not 0 <= i < len(self.ranks):
                raise IndexError('invalid test index')
            m |= 1 << i
        return m

    def _forced(self, f, u):
        return not u or (bool(f) and min(self.ranks[i] for i in _bits(f))
                         <= min(self.ranks[i] for i in _bits(u)))

    def _safe(self, f, u):
        self.work['states'] += 1
        if not self._forced(f, u):
            return False
        if not u:
            return True
        for e in self.edges:
            if e & f:
                self.work['steps'] += 1
                if self._plan(f & ~e, u | e, self.budget) is None:
                    return False
        return True

    def _plan(self, f, u, limit):
        threshold = min((self.ranks[i] for i in _bits(f)), default=float('inf'))
        required = tuple(i for i in _bits(u) if self.ranks[i] < threshold)
        if len(required) > limit:
            return None
        left = u ^ self._mask(required)
        for k in range(min(limit - len(required), left.bit_count()) + 1):
            for extra in combinations(_bits(left), k):
                self.work['choices'] += 1
                if self._solve(f, left ^ self._mask(extra)):
                    return required + extra
        return None

    def repair(self, failed, pending, limit=None):
        """Minimax inspection set. Drop queried indices from pending afterwards."""
        f, u = self._mask(failed), self._mask(pending)
        if f & u:
            raise ValueError('overlapping statuses')
        if limit is None:
            limit = len(self.ranks)
        if type(limit) is not int or limit < 0:
            raise ValueError('invalid inspection limit')
        return self._plan(f, u, limit)

    def viable(self, failed, pending):
        return self.repair(failed, pending, 0) is not None
