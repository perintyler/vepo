"""Canonical maximal partial orders contained in a union of schedule languages."""
from collections import deque
from functools import lru_cache

from flexible import extend
from progress import _bits


def contains(order, required):
    """Relation containment, opposite to language containment."""
    return all(not d & ~x for x, d in zip(order, required, strict=True))


@lru_cache(512)
def generators(order):
    out = []
    for j, d in enumerate(order):
        parents = d ^ (1 << j)
        for i in _bits(parents):
            parents &= ~(order[i] ^ (1 << i))
        out.extend((i, j) for i in _bits(parents))
    return out


def insert(order, edges):
    for i, j in edges:
        if order[j] >> i & 1:
            continue
        if order[i] >> j & 1:
            return None
        order = extend(order, i, j)
    return order


class Maximal:
    """Orders must be reflexive, transitive predecessor masks on the same jobs."""

    def __init__(self, orders, limit=100000):
        self.front = {}
        self.queue = deque()
        self.nodes = self.pairs = 0
        self.limit = limit
        for q in orders:
            self._add(tuple(q))
        while self.queue:
            a, b = self.queue.popleft()
            if a in self.front and b in self.front:
                self._combine(a, b)
        self.orders = tuple(self.front)

    def _known(self, q):
        return any(contains(q, p) for p in self.front)

    def _add(self, q):
        if self._known(q):
            return
        for p in list(self.front):
            if contains(p, q):
                del self.front[p]
            else:
                self.queue.append((p, q))
        self.front[q] = True

    def _combine(self, a, b):
        self.pairs += 1
        start = tuple(x & y for x, y in zip(a, b))
        left = [(x, y) for x, y in generators(a) if not start[y] >> x & 1]
        right = [(u, v) for u, v in generators(b) if not start[v] >> u & 1]
        seen = set()

        def branch(q):
            if q in seen:
                return
            self.nodes += 1
            if self.nodes > self.limit:
                raise OverflowError("saturation budget")
            seen.add(q)
            if self._known(q):
                return
            for x, y in left:
                if q[y] >> x & 1:
                    continue
                for u, v in right:
                    if q[v] >> u & 1 or (q[v] >> x & 1 and q[y] >> u & 1):
                        continue
                    for option in (((x, v), (u, y)), ((x, y),), ((u, v),)):
                        child = insert(q, option)
                        if child is not None:
                            branch(child)
                    return
            self._add(q)

        branch(start)
