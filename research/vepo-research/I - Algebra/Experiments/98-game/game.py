"""Optimal worst-case repair of a public first-failure test certificate."""

from collections import Counter
from dataclasses import dataclass
from math import inf


@dataclass(frozen=True)
class _Part:
    unknown: int
    failed: int
    dirty: int
    first: int
    short: float
    long: tuple


class Audit:
    """Ordered tests with independent adversarial invalidations. See GAME.md.

    Ranks are nondecreasing integers. Each status is True for pass,
    False for failure, or None for unknown. step reads requested indices
    via a callback with stable boolean results for the whole step.
    """

    def __init__(self, ranks, d, b, status=None, *, work=None):
        ranks = tuple(ranks)
        if any(type(k) is not int for k in ranks) or tuple(sorted(ranks)) != ranks:
            raise ValueError('expected nondecreasing integer ranks')
        if type(d) is not int or type(b) is not int or not 1 <= d <= b:
            raise ValueError('expected 1 <= invalidation bound <= inspection budget')
        self.ranks = ranks
        self.d, self.b = d, b
        self.n = n = len(ranks)
        self.work = work if work is not None else Counter()
        states = [None] * n if status is None else list(status)
        if len(states) != n:
            raise ValueError('status count')
        self._base = 1 << (max(1, n) - 1).bit_length()
        blank = _Part(0, 0, n, n, -inf, (-inf,) * d)
        self._tree = [blank] * (2 * self._base)
        for i, s in enumerate(states):
            self._tree[self._base + i] = self._leaf(i, s)
        for j in range(self._base - 1, 0, -1):
            self._tree[j] = self._join(self._tree[2*j], self._tree[2*j+1])

    def _delta(self, residue, count):
        # Increase of (b-d)*ceil(f/d), depending only on incoming residue.
        return (self.b - self.d) * ((residue + count + self.d - 1) // self.d
                                     - (residue != 0))

    def _leaf(self, i, status):
        if status is not None and type(status) is not bool:
            raise ValueError('expected boolean or None')
        u, f = int(status is None), int(status is False)
        cut = i+1 == self.n or self.ranks[i] != self.ranks[i+1]
        short = u if cut and i+1 <= self.b and not f else -inf
        long = tuple(u - self._delta(r, f) if cut and i+1 > self.b else -inf
                     for r in range(self.d))
        return _Part(u, f, i if u else self.n, i if f else self.n, short, long)

    def _join(self, a, b):
        short = a.short if a.failed else max(a.short, a.unknown + b.short)
        long = tuple(max(a.long[r], a.unknown - self._delta(r, a.failed)
                         + b.long[(r + a.failed) % self.d]) for r in range(self.d))
        return _Part(a.unknown + b.unknown, a.failed + b.failed,
                     min(a.dirty, b.dirty), min(a.first, b.first), short, long)

    def _set(self, i, status):
        j = self._base + i
        part = self._leaf(i, status)
        while self._tree[j] != part:
            self._tree[j] = part
            if j == 1:
                break
            j //= 2
            part = self._join(self._tree[2*j], self._tree[2*j+1])

    def needed(self):
        """Minimum worst-case probes now to permit budget b forever after."""
        root = self._tree[1]
        return max(0, root.short, root.long[0])

    def repair(self, inspect):
        """Settle a new certificate. Initialization can exceed the step budget."""
        while self.needed():
            j = self._tree[1].dirty
            result = inspect(j)
            if type(result) is not bool:
                raise ValueError('expected boolean observation')
            self.work['queries'] += 1
            self._set(j, result)
        j = self._tree[1].first
        return self.ranks[j] if j < self.n else None

    def step(self, invalidated, inspect):
        """Invalidate at most d current tests, then restore the guarantee."""
        if self.needed():
            raise ValueError('initial certificate needs repair')
        changed = set(invalidated)
        if len(changed) > self.d:
            raise ValueError('invalidation bound')
        if any(type(i) is not int or not 0 <= i < self.n for i in changed):
            raise IndexError('invalid test')
        for i in changed:
            self._set(i, None)
        assert self.needed() <= self.b
        return self.repair(inspect)
