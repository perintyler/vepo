"""Exact online first-failure certification with singleton/pair resets."""

from collections import Counter
from math import inf


class _Tree:
    def __init__(self, n, blank, merge):
        self.base = 1 << (max(1, n) - 1).bit_length()
        self.data = [blank] * (2 * self.base)
        self.merge = merge

    def set(self, i, value):
        i += self.base
        while value != self.data[i]:
            self.data[i] = value
            if i == 1:
                return
            i //= 2
            value = self.merge(self.data[2*i], self.data[2*i+1])

    def top(self):
        return self.data[1]


def _concat(a, b):
    # Total sum and maximum nonempty prefix sum of the difference array.
    return (a[0] + b[0], max(a[1], a[0] + b[1]))


class Directed:
    """First failed rank or None. See DIRECTED.md.

    The declared footprints contain at most two test indices each.
    Pass True, False, None for pass, failure and unknown respectively.
    Call repair to initialize, then step on each announced invalidation.
    """

    def __init__(self, ranks, footprints, status=None, *, work=None):
        self.ranks = tuple(ranks)
        if any(type(r) is not int for r in self.ranks):
            raise ValueError('integer ranks required')
        self.work = work if work is not None else Counter()
        self.n = n = len(self.ranks)
        scale = {r: j for j, r in enumerate(sorted(set(self.ranks)))}
        self._end = end = len(scale)
        self._rank = rank = [scale[r] for r in self.ranks]
        self._edges = {self._edge(e) for e in footprints}
        adjacent = [[] for _ in rank]
        touched = set()
        for e in self._edges:
            touched.update(e)
            if len(e) == 2:
                a, b = e
                adjacent[a].append(b)
                adjacent[b].append(a)
        self._target = [None] * n
        self._until = [end] * n
        self._weight = [1 if i in touched else n+1 for i in range(n)]
        counts = [0] * n
        for i, row in enumerate(adjacent):
            if not row:
                continue
            j = min(row, key=rank.__getitem__)
            second = min((rank[v] for v in row if v != j), default=end)
            if rank[i] <= rank[j] < second:
                self._target[i] = (j, counts[j])
                counts[j] += 1
                self._until[i] = second
            else:
                self._until[i] = max(rank[i], rank[j])
        self._incoming = [_Tree(counts[i], rank[i], max) for i in range(n)]
        self._difference = _Tree(end, (0, 0), _concat)
        self._waiting = _Tree(n, (inf, n), min)
        self._failure = _Tree(n, inf, min)
        self._status = [True] * n
        values = [None] * n if status is None else list(status)
        if len(values) != n:
            raise ValueError('status count')
        for i, value in enumerate(values):
            self._set(i, value)

    def _edge(self, items):
        values = tuple(items)
        if any(type(i) is not int or not 0 <= i < self.n for i in values):
            raise IndexError('invalid test')
        e = frozenset(values)
        if len(e) > 2:
            raise ValueError('too many tests')
        return e

    def _add(self, j, d):
        if j < self._end:
            tree = self._difference
            x = tree.data[j + tree.base][0] + d
            tree.set(j, (x, x))
            self.work['changes'] += 1

    def _charge(self, i, sign):
        start = self._rank[i]
        stop = self._end if self._status[i] is None else self._incoming[i].top()
        if start < stop:
            self._add(start, sign)
            self._add(stop, -sign)
        if self._status[i] is False and start < self._until[i]:
            credit = self._weight[i] * sign
            self._add(start, -credit)
            self._add(self._until[i], credit)

    def _queue(self, i):
        value = (self._incoming[i].top(), i) if self._status[i] is None else (inf, self.n)
        self._waiting.set(i, value)

    def _set(self, i, value):
        if value is not None and type(value) is not bool:
            raise ValueError('expected boolean or None')
        old = self._status[i]
        if old is value:
            return
        self._charge(i, -1)
        if self._target[i] and (old is False or value is False):
            j, slot = self._target[i]
            self._charge(j, -1)
            self._incoming[j].set(slot, self._until[i] if value is False else self._rank[j])
            self._charge(j, 1)
            self._queue(j)
        self._status[i] = value
        self._charge(i, 1)
        self._queue(i)
        self._failure.set(i, self.ranks[i] if value is False else inf)

    def needed(self):
        """Minimax probes now, assuming two per step afterwards."""
        return max(0, self._difference.top()[1])

    def deferrable(self):
        """Passed tests that could individually be forgotten in a safe state."""
        if self.needed():
            raise ValueError('unsafe state')
        tree = self._difference
        total = 0
        last = -1
        for j in range(self._end):
            total += tree.data[tree.base + j][0]
            if total == 0:
                last = j
        return frozenset(i for i, v in enumerate(self._status)
                         if v is True and self._incoming[i].top() > last)

    def repair(self, inspect):
        while self.needed():
            j, i = self._waiting.top()
            assert j < self._end
            v = inspect(i)
            if type(v) is not bool:
                raise ValueError('expected boolean observation')
            self.work['queries'] += 1
            self._set(i, v)
        rank = self._failure.top()
        return None if rank == inf else rank

    def step(self, invalidated, inspect):
        if self.needed():
            raise ValueError('initial certificate needs repair')
        e = self._edge(invalidated)
        if e and e not in self._edges:
            raise ValueError('undeclared footprint')
        for i in e:
            self._set(i, None)
        assert self.needed() <= 2
        return self.repair(inspect)
