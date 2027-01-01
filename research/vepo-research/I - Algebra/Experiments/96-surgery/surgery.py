"""Maintain the first violating history by a fixed path of token tests."""

from collections import Counter
from dataclasses import dataclass

from choose import cheapest
from orbit import alignments


@dataclass(frozen=True)
class Index:
    slots: int
    probes: tuple
    # (left storage index, right storage index, first coalescence rank)
    edges: tuple
    length_failure: int | None

    def monitor(self, data, *, work=None):
        return Monitor(self, data, work)


def compile_index(first, second, choices, root, costs, *, storage=None,
                  work=None, max_shift=8192):
    """Compile before seeing the stored tokens. See SURGERY.md for aliasing."""
    if work is None:
        work = Counter()
    p, q = tuple(map(tuple, first)), tuple(map(tuple, second))
    probes = cheapest(p, q, choices, root, costs, exact_support=False,
                      max_shift=max_shift, work=work)
    n, tests = alignments(p, q, (s for _, s in probes))
    if storage is None:
        storage = range(n)
    else:
        storage = tuple(storage)
        if len(storage) != n or any(type(i) is not int or i < 0 for i in storage):
            raise ValueError('invalid storage map')
        n = len(set(storage))
        if any(i >= n for i in storage):
            raise ValueError('expected dense storage indices')

    parent = list(range(n))
    size = [1] * n
    head = parent.copy()
    tail = parent.copy()

    def root_of(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    edges = []
    useful = []
    limit = None
    for probe in probes:
        rank = len(useful)
        runs = tests[probe[1]]
        if runs is None:
            limit = rank
            useful.append(probe)
            break
        old = len(edges)
        for a, b, width in runs:
            work['aligned'] += width
            for j in range(width):
                x = root_of(storage[a + j])
                y = root_of(storage[b + j])
                if x == y:
                    continue
                if size[x] < size[y]:
                    x, y = y, x
                # Joining only endpoints preserves the path invariant.
                edges.append((tail[x], head[y], rank))
                parent[y] = x
                size[x] += size[y]
                tail[x] = tail[y]
        if len(edges) != old:
            useful.append(probe)
    work['edges'] += len(edges)
    return Index(n, tuple(useful), tuple(edges), limit)


class Monitor:
    """Point updates and atomic batches. Input tokens must have stable equality."""

    def __init__(self, index, data, work):
        self.index = index
        self.work = work if work is not None else Counter()
        self._data = list(data)
        if len(self._data) != index.slots:
            raise ValueError('wrong payload size')
        self._incident = [[] for _ in self._data]
        self._base = 1 << (max(1, len(index.edges)) - 1).bit_length()
        self._none = len(index.probes)
        self._tree = [self._none] * (2 * self._base)
        for k, (a, b, _) in enumerate(index.edges):
            self._incident[a].append(k)
            self._incident[b].append(k)
            self._tree[self._base + k] = self._value(k)
        for j in range(self._base - 1, 0, -1):
            self._tree[j] = min(self._tree[2*j], self._tree[2*j + 1])

    def _value(self, k):
        a, b, rank = self.index.edges[k]
        self.work['comparisons'] += 1
        return self._none if self._data[a] == self._data[b] else rank

    def earliest(self):
        rank = self._tree[1]
        if rank < self._none:
            return self.index.probes[rank]
        fallback = self.index.length_failure
        return None if fallback is None else self.index.probes[fallback]

    def replace(self, position, value):
        return self.batch([(position, value)])

    def batch(self, edits):
        """Check indices first. Last assignment to each position wins."""
        edits = tuple(edits)
        if any(type(i) is not int or not 0 <= i < len(self._data) for i, _ in edits):
            raise IndexError('invalid position')
        affected = set()
        for i, value in edits:
            self._data[i] = value
            affected.update(self._incident[i])
        for k in affected:
            j = self._base + k
            value = self._value(k)
            while value != self._tree[j]:
                self._tree[j] = value
                if j == 1:
                    break
                j //= 2
                self.work['minima'] += 1
                value = min(self._tree[2*j], self._tree[2*j + 1])
        return self.earliest()
