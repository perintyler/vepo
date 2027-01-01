"""Exact partial progress messages stable under further local union."""
from functools import lru_cache
from typing import NamedTuple

from progress import _bits
from residuals import upsets


class Label(NamedTuple):
    required: int
    selected: int


class Ports:
    def __init__(self, down, both=False):
        self.down = tuple(down)
        self.full = (1 << len(down))-1
        self.both = both
        parents = []
        for i, x in enumerate(down):
            lower = x ^ (1 << i)
            covers = lower
            for j in _bits(lower):
                covers &= ~(down[j] ^ (1 << j))
            parents.append(covers)
        self.parents = parents
        self.children = upsets(parents)

        @lru_cache(10000)
        def borders(s):
            out = sum(1 << i for i in _bits(s) if self.children[i] & ~s)
            inc = sum(1 << i for i in _bits(s) if self.parents[i] & ~s)
            return out, out | inc if both else out
        self.borders = borders

    def lower(self, mask):
        lo = 0
        for i in _bits(mask):
            lo |= self.down[i]
        return lo

    def encode(self, s, x):
        if s < 0 or s & ~self.full or x < 0 or x & ~s:
            raise ValueError("bad job set")
        need = self.lower(x)
        if need & s & ~x:
            return None
        return Label(0 if self.both else need & ~s, x & self.borders(s)[1])

    @staticmethod
    def union(x, y):
        return Label(x.required | y.required, x.selected | y.selected)

    def meet(self, x, y):
        if not self.both:
            raise ValueError("meet needs both boundaries")
        return Label(0, x.selected & y.selected)

    def combine(self, a, x, b, y):
        """Combine labelled disjoint domains. None propagates terminal invalidity."""
        if a & b or a < 0 or b < 0 or (a | b) & ~self.full:
            raise ValueError("expected disjoint domains")
        if x is None or y is None:
            return None
        p = self.lower(x.selected) & ~a if self.both else x.required
        q = self.lower(y.selected) & ~b if self.both else y.required
        if p & self.borders(b)[0] & ~y.selected or q & self.borders(a)[0] & ~x.selected:
            return None
        mask = a | b
        return Label((x.required | y.required) & ~mask,
                     (x.selected | y.selected) & self.borders(mask)[1])
