"""Distributed messages for disjoint ranked pair audits. See BALANCE.md."""

from collections import Counter
from math import comb, inf
from itertools import accumulate

from directed import Directed, _Tree, _concat


def _block(n, ranks, k):
    return (comb(ranks, k) * comb(2*n, k)) << k


def size(n, ranks):
    """Number of codes in the envelope. Not every code is realizable."""
    if any(type(v) is not int or v < 0 for v in (n, ranks)):
        raise ValueError('nonnegative dimensions required')
    return sum(_block(n, ranks, k) for k in range(min(n, ranks) + 1))


def _rank(xs):
    return sum(comb(x, i) for i, x in enumerate(xs, 1))


def _unrank(limit, k, code):
    indices = []
    while k:
        lo, hi = k-1, limit
        while lo+1 < hi:
            mid = (lo+hi)//2
            if comb(mid, k) <= code:
                lo = mid
            else:
                hi = mid
        indices.append(lo)
        code -= comb(lo, k)
        limit = lo
        k -= 1
    return reversed(indices)


def encode(n, ranks, changes):
    """Encode nonzero first differences, indexed from zero."""
    size(n, ranks)
    items = sorted(changes.items())
    k = len(items)
    if k > n or any(type(i) is not int or not 0 <= i < ranks or
                    type(v) is not int or not v for i, v in items):
        raise ValueError('invalid changes')
    if sum(abs(v) for _, v in items) > 2*n:
        raise ValueError('excess variation')
    start = sum(_block(n, ranks, j) for j in range(k))
    support = _rank(i for i, _ in items)
    ends = _rank(s-1 for s in accumulate(abs(v) for _, v in items))
    signs = sum(1 << j for j, (_, v) in enumerate(items) if v < 0)
    return start + ((support * comb(2*n, k) + ends) << k) + signs


def decode(n, ranks, code):
    """Return a sparse first-difference dictionary."""
    if type(code) is not int or not 0 <= code < size(n, ranks):
        raise ValueError('invalid code')
    k = 0
    while code >= _block(n, ranks, k):
        code -= _block(n, ranks, k)
        k += 1
    a, b = divmod(code >> k, comb(2*n, k))
    ends = _unrank(2*n, k, b)
    result = {}
    prev = -1
    for j, i in enumerate(_unrank(ranks, k, a)):
        end = next(ends)
        result[i] = (prev-end) if code >> j & 1 else (end-prev)
        prev = end
    return result


class Site(Directed):
    """An honest local owner. All local tests must be touchable."""

    def __init__(self, ranks, footprints, status=None):
        self._log = Counter()
        super().__init__(ranks, footprints, status)
        if any(w != 1 for w in self._weight):
            raise ValueError('permanent tests outside this protocol')
        self._scale = sorted(set(self.ranks))
        self._log.clear()

    def _add(self, j, d):
        super()._add(j, d)
        if j < self._end:
            self._log[j] += d

    def _keys(self, R):
        j, _ = self._waiting.top()
        failure = self._failure.top()
        return self._scale[j] if j < self._end else R, R if failure == inf else failure

    def snapshot(self, R):
        tree = self._difference
        if self._scale and (self._scale[0] < 0 or self._scale[-1] >= R):
            raise ValueError('rank outside common scale')
        diff = {r: tree.data[tree.base+j][0] for j, r in enumerate(self._scale)}
        return encode(self.n, R, {i: v for i, v in diff.items() if v}), self._keys(R)

    def _send(self, R):
        units = tuple((self._scale[j], 1 if v > 0 else -1)
                      for j, v in sorted(self._log.items()) for _ in range(abs(v)))
        assert len(units) <= 24
        self._log.clear()
        return units, self._keys(R)

    def reset(self, R, items):
        edge = self._edge(items)
        if edge and edge not in self._edges:
            raise ValueError('undeclared footprint')
        for i in edge:
            self._set(i, None)
        return self._send(R)

    def query(self, R, inspect):
        j, i = self._waiting.top()
        if j >= self._end:
            raise ValueError('nothing exposed')
        value = inspect(i)
        if type(value) is not bool:
            raise ValueError('boolean required')
        self._set(i, value)
        return self._send(R)


class Board:
    """Public coordinator. Start once with one snapshot from each site."""

    def __init__(self, R, snapshots):
        self.R = R
        self.work = Counter()
        self._debt = _Tree(R, (0, 0), _concat)
        snapshots = list(snapshots)
        self._next = _Tree(len(snapshots), (inf, inf), min)
        self._first = _Tree(len(snapshots), R, min)
        self._count = len(snapshots)
        for i, (n, (code, keys)) in enumerate(snapshots):
            self.work['summary_bits'] += (size(n, R)-1).bit_length()
            self.work['key_bits'] += 2*R.bit_length()
            self._apply(i, decode(n, R, code).items(), keys)

    def _apply(self, i, delta, keys):
        j, failure = keys
        self._next.set(i, (j, i))
        self._first.set(i, failure)
        tree = self._debt
        for r, d in delta:
            x = tree.data[tree.base+r][0] + d
            tree.set(r, (x, x))

    def receive(self, i, message):
        units, keys = message
        width = max(0, self.R-1).bit_length()
        self.work['messages'] += 1
        self.work['update_bits'] += 5 + (1+width)*len(units) + 2*self.R.bit_length()
        self._apply(i, units, keys)

    def needed(self):
        return max(0, self._debt.top()[1])

    def dispatch(self):
        if not self.needed():
            return None
        self.work['queries'] += 1
        self.work['dispatch_bits'] += (self._count-1).bit_length()
        return self._next.top()[1]

    def answer(self):
        if self.needed():
            raise ValueError('unsettled certificate')
        v = self._first.top()
        return None if v == self.R else v
