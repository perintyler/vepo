"""Reconstruct a three-phase history price from chronological evaluations."""

from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)
class Surface:
    baseline: int
    costs: tuple
    edges: tuple
    queries: int
    rectangles: int

    def price(self, phases):
        """Return None on order violation. Assume all orders arise from paths."""
        x = tuple(phases)
        if len(x) != len(self.costs) or any(type(a) is not int or not 0 <= a < 3 for a in x):
            raise ValueError("expected a ternary vector")
        if any(x[i] > x[j] for i, j, _ in self.edges):
            return None
        return (self.baseline+sum(row[t] for row, t in zip(self.costs, x))
                + sum(w for i, j, w in self.edges if x[i] < x[j]))


def reconstruct(n, price):
    """price(a,b) quotes phases 0 before a, 1 on [a,b), 2 thereafter.

    All chronological quotes must be available. Assume additive integer
    unary prices and nonnegative split weights on ordered path pairs.
    """
    if type(n) is not int or n < 0:
        raise ValueError("bad number of jobs")

    @cache
    def ask(a, b):
        v = price(a, b)
        if type(v) is not int:
            raise ValueError("expected an integer quote")
        return v

    baseline = ask(0, n)
    first = [ask(i, n)-baseline for i in range(n+1)]
    last = [ask(0, i)-baseline for i in range(n+1)]

    def crossing(a, b):
        return baseline+first[a]+last[b]-ask(a, b)

    def mass(a, b, c, d):
        return crossing(b, c)-crossing(a, c)-crossing(b, d)+crossing(a, d)

    found = []
    rectangles = 0

    def visit(a, b, c, d, total):
        nonlocal rectangles
        rectangles += 1
        if total < 0:
            raise ValueError("negative rectangle mass")
        if total == 0:
            return
        if b-a == d-c == 1:
            found.append((a, c, total))
            return
        if b-a >= d-c:
            m = (a+b)//2
            left = mass(a, m, c, d)
            visit(a, m, c, d, left)
            visit(m, b, c, d, total-left)
        else:
            m = (c+d)//2
            left = mass(a, b, c, m)
            visit(a, b, c, m, left)
            visit(a, b, m, d, total-left)

    def triangle(a, b):
        if b-a < 2:
            return
        m = (a+b)//2
        visit(a, m, m, b, mass(a, m, m, b))
        triangle(a, m)
        triangle(m, b)

    triangle(0, n)
    # slope[i] is change in the cost of a single cut moving past job i.
    slope = [0]*n
    for i, j, w in found:
        slope[i] += w
        slope[j] -= w
    rows = tuple((first[i+1]-first[i]-slope[i], 0, last[i]-last[i+1]+slope[i])
                 for i in range(n))
    return Surface(baseline, rows, tuple(sorted(found)), ask.cache_info().misses, rectangles)
