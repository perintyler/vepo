"""Independent integer checks for ordered checkpoint schedules."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Receipt:
    price: int
    lower: int
    scale: int
    # Nonnegative scaled local regrets. Each edge uses its own offset.
    unary: tuple
    offsets: tuple

    @property
    def slack(self):
        return self.price*self.scale-self.lower

    @property
    def certified(self):
        return 0 <= self.slack < self.scale


def _problem(costs, pairs, phases):
    rows = tuple(map(tuple, costs))
    edges = tuple(map(tuple, pairs))
    x = tuple(phases)
    n = len(rows)
    h = len(rows[0]) if n else 1
    if not h or any(len(c) != h or any(type(y) is not int for y in c)
                    for c in rows):
        raise ValueError("expected rectangular integer rows")
    if len(x) != n or any(type(y) is not int or not 0 <= y < h for y in x):
        raise ValueError("invalid schedule")
    for i, j, w in edges:
        if (any(type(t) is not int for t in (i, j, w))
                or not 0 <= i < j < n or w < 0 or x[i] > x[j]):
            raise ValueError("invalid pair or order violation")
    return rows, edges, x, h


def check(costs, pairs, phases, scale, prices):
    """Supply h-1 signed integers per edge. Phase zero has price zero.

    Returns a checked lower bound in units of 1/scale and the actual
    integer witness price. Only receipt.certified establishes optimality.
    """
    rows, edges, x, h = _problem(costs, pairs, phases)
    prices = tuple(map(tuple, prices))
    if type(scale) is not int or scale < 1 or len(prices) != len(edges):
        raise ValueError("bad scale or price count")
    value = sum(c[a] for c, a in zip(rows, x))
    unary = [[v*scale for v in c] for c in rows]
    offsets = []
    for (i, j, w), row in zip(edges, prices):
        if len(row) != h-1 or any(type(v) is not int for v in row):
            raise ValueError("invalid price row")
        if x[i] != x[j]:
            value += w
        prefix = offset = 0
        for b, f in enumerate(row, 1):
            unary[i][b] -= f
            unary[j][b] += f
            offset = min(offset, w*scale+prefix-f)
            prefix = min(prefix, f)
        offsets.append(offset)
    minima = list(map(min, unary))
    regret = tuple(tuple(v-m for v in c) for c, m in zip(unary, minima))
    return Receipt(value, sum(offsets)+sum(minima), scale, regret, tuple(offsets))


def candidates(costs, pairs, phases, passes=500, omega=1.9):
    """Heuristic floating producer. Each yielded price table needs check()."""
    rows, edges, x, h = _problem(costs, pairs, phases)
    inc = [[] for _ in rows]
    f = [[0.0]*h for _ in edges]
    for k, (i, j, w) in enumerate(edges):
        inc[i].append((f[k], -1))
        inc[j].append((f[k], 1))
    for t in range(1, passes+1):
        for i, incident in enumerate(inc):
            a = x[i]
            if not incident:
                continue
            for b in range(h):
                if a == b:
                    continue
                gap = rows[i][a]-rows[i][b]
                for r, sign in incident:
                    gap += sign*(r[a]-r[b])
                if gap > 0:
                    d = omega*gap/(2*len(incident))
                    for r, sign in incident:
                        r[b] += sign*d
                        r[a] -= sign*d
        for (i, j, w), r in zip(edges, f):
            for b in range(1, h):
                for a in range(b):
                    d = r[b]-r[a]-w
                    if d > 0 or (a == x[i] and b == x[j]):
                        r[b] -= omega*d/2
                        r[a] += omega*d/2
        if t == passes or t & (t-1) == 0:
            yield t, tuple(tuple(v-r[0] for v in r[1:]) for r in f)


def quantize(table, scale):
    return tuple(tuple(round(scale*v) for v in r) for r in table)
