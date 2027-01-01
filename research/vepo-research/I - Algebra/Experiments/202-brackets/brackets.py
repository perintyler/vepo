"""Ordered reduction tree synthesis for three report interfaces."""
from functools import lru_cache
from typing import NamedTuple

from cutrank import family
from ports import Ports
from progress import _bits
from residuals import upsets


class Reduction(NamedTuple):
    entries: int
    peak: int
    tree: object


class Prices:
    def __init__(self, down, budget=3000000):
        self.ports = Ports(down, both=True)
        self.up = upsets(down)
        self.budget = budget
        self.used = 0
        self.cache = {}

    def __call__(self, mask):
        if mask in self.cache:
            return self.cache[mask]
        p = self.ports
        if mask < 0 or mask & ~p.full:
            raise ValueError("unknown job")
        out, border = p.borders(mask)
        quotient = (p.full ^ mask) | out
        rows = [p.down[i] for i in _bits(mask)]
        joins, n = family((x & quotient for x in rows), self.budget-self.used)
        self.used += n
        both, n = family((x & border for x in rows), self.budget-self.used)
        self.used += n
        live = set()
        for z in joins:
            blocked = 0
            for v in _bits(out & ~z):
                blocked |= self.up[v]
            live.add((z & ~mask, blocked & ~mask))
        result = len(live), len(joins), len(both)
        self.cache[mask] = result
        return result


def optimize(order, height, price, budget=1000000):
    """Minimum total entries, then peak live labels. Price must be a domain invariant."""
    n = len(order)
    if not n or sorted(order) != list(range(n)) or height < (n-1).bit_length():
        raise ValueError("bad order or insufficient height")
    prefix = [0]
    for i in order:
        prefix.append(prefix[-1] | (1 << i))
    calls = 0

    @lru_cache(None)
    def solve(i, j, h):
        nonlocal calls
        size = price(prefix[j] ^ prefix[i])
        if i+1 == j:
            return size, Reduction(0, size, order[i])
        cap = 1 << (h-1)
        best = None
        for k in range(max(i+1, j-cap), min(j-1, i+cap)+1):
            calls += 1
            if calls > budget:
                raise OverflowError("split budget")
            a, x = solve(i, k, h-1)
            b, y = solve(k, j, h-1)
            key = x.entries+y.entries+a*b, max(x.peak, y.peak, size)
            if best is None or key < best[:2]:
                best = Reduction(*key, (x.tree, y.tree))
        return size, best

    _, best = solve(0, n, min(height, n-1))
    return best, solve.cache_info().currsize, calls
