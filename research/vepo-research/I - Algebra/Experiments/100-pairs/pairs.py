"""Minimax one-rank verification after singleton or pair invalidations."""

from collections import Counter


class PairAudit:
    """Maintain the truth of 'all pass'. See PAIRS.md.

    Indices are 0 through n-1. Status is True (pass), False (fail) or
    None (unknown). The caller declares every possible change footprint
    at construction and supplies a stable boolean test callback per step.
    """

    def __init__(self, n, footprints, status=None, *, work=None):
        if type(n) is not int or n < 0:
            raise ValueError('expected nonnegative test count')
        self.work = work if work is not None else Counter()
        self.n = n
        self._edges = {self._edge(e) for e in footprints}
        incident = [[] for _ in range(n)]
        for e in self._edges:
            for v in e:
                incident[v].append(e)
        self._unique = []
        for row in incident:
            pairs = [e for e in row if len(e) == 2]
            maximal = pairs or row
            self._unique.append(maximal[0] if len(maximal) == 1 else None)
        self._fixed = [not row for row in incident]
        self._forced = Counter()
        self._covered = [0] * n
        self._union = self._permanent = self._failures = 0
        self._status = [True] * n
        self._outside = []
        self._pos = [-1] * n
        values = [None] * n if status is None else list(status)
        if len(values) != n:
            raise ValueError('status count')
        for i in reversed(range(n)):
            self._set(i, values[i])

    def _edge(self, items):
        values = tuple(items)
        if any(type(i) is not int or not 0 <= i < self.n for i in values):
            raise IndexError('invalid test')
        e = frozenset(values)
        if len(e) > 2:
            raise ValueError('too many tests')
        return e

    def _refresh(self, i):
        self.work['refresh'] += 1
        k = self._pos[i]
        outside = self._status[i] is None and not self._covered[i]
        if k < 0 and outside:
            self._pos[i] = len(self._outside)
            self._outside.append(i)
        elif k >= 0 and not outside:
            last = self._outside[-1]
            self._outside[k] = last
            self._pos[last] = k
            self._outside.pop()
            self._pos[i] = -1

    def _set(self, i, value):
        if value is not None and type(value) is not bool:
            raise ValueError('expected boolean or None')
        d = int(value is False) - int(self._status[i] is False)
        self._status[i] = value
        self._failures += d
        self._permanent += d * self._fixed[i]
        e = self._unique[i]
        if d and e:
            was_forced = bool(self._forced[e])
            self._forced[e] += d
            if not self._forced[e]:
                del self._forced[e]
            if was_forced != bool(self._forced[e]):
                for v in e:
                    was_covered = bool(self._covered[v])
                    self._covered[v] += d
                    if was_covered != bool(self._covered[v]):
                        self._union += d
                    self._refresh(v)
        self._refresh(i)

    def needed(self):
        """Worst-case minimum queries now with two allowed each later step."""
        if self._permanent:
            return 0
        return max(0, len(self._outside) + self._union - 2 * len(self._forced))

    def repair(self, inspect):
        """Obtain a safe initial certificate or settle an interrupted query."""
        while self.needed():
            i = self._outside[-1]
            result = inspect(i)
            if type(result) is not bool:
                raise ValueError('expected boolean observation')
            self.work['queries'] += 1
            self._set(i, result)
        return not self._failures

    def step(self, invalidated, inspect):
        if self.needed():
            raise ValueError('initial certificate needs repair')
        e = self._edge(invalidated)
        if e and e not in self._edges:
            raise ValueError('undeclared footprint')
        for i in sorted(e):
            self._set(i, None)
        assert self.needed() <= 2
        return self.repair(inspect)
