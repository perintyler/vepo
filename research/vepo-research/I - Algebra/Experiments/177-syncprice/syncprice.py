"""Trade precedence for smaller recovery reports on paired checks and writes."""
from dataclasses import dataclass
from functools import lru_cache

from progress import _bits


@dataclass(frozen=True)
class Blocks:
    groups: tuple
    cost: int

    def label(self, writes):
        if writes < 0 or writes >> sum(x.bit_count() for x in self.groups):
            raise ValueError("unknown write")
        return sum(1 << i for i, g in enumerate(self.groups) if writes & g)

    def tests(self, label):
        if not 0 <= label < 1 << len(self.groups):
            raise ValueError("unknown report")
        return sum(self.groups[i] for i in _bits(label))


def balanced(n, bits):
    if n < 1 or bits < 1:
        raise ValueError("expected positive parameters")
    bits = min(n, bits)
    r, extra = divmod(n, bits)
    groups = []
    start = cost = 0
    for i in range(bits):
        size = r + (i < extra)
        groups.append(((1 << size)-1) << start)
        start += size
        cost += size*size
    return Blocks(tuple(groups), cost)


def clique(rows, budget=50_000):
    """Count a recursively certified family of pairwise incompatible cuts.
    Rows are masks of prerequisite tests for each write, including its own.
    """
    rows = tuple(rows)
    n = len(rows)
    cols = [0]*n
    for i, row in enumerate(rows):
        if row < 0 or row >> n or not row >> i & 1:
            raise ValueError("expected a reflexive relation")
        for j in _bits(row):
            cols[j] |= 1 << i
    visited = 0

    @lru_cache(None)
    def count(mask):
        nonlocal visited
        if not mask:
            return 1
        visited += 1
        if visited > budget:
            raise OverflowError("subproblem budget")

        def degree(i):
            return (mask & rows[i]).bit_count() + (mask & cols[i]).bit_count()

        j = min(_bits(mask), key=degree)
        return count(mask & ~cols[j])+count(mask & ~rows[j])

    return count((1 << n)-1)
