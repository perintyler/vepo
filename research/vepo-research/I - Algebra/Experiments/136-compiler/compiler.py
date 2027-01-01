"""Compile a quadratic Boolean objective to a guarded three-phase history."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class History:
    variables: int
    pins: tuple
    arcs: tuple
    offset: int
    scale: int

    def encode(self, x):
        if len(x) != self.variables or any(type(v) is not int or v not in (0, 1) for v in x):
            raise ValueError("expected a binary vector")
        bits = tuple(t for a in (*x, 1, 1) for t in (a, 1-a))
        return (0, *bits, 1, *(2*v for v in bits), *(1+v for v in bits), 2)

    def price(self, labels):
        if (len(labels) != self.pins[-1]+1
                or any(type(v) is not int or not 0 <= v <= 2 for v in labels)
                or any(labels[i] != v for v, i in enumerate(self.pins))
                or any(labels[i] > labels[j] for i, j, _ in self.arcs)):
            raise ValueError("illegal phase vector")
        return sum(w for i, j, w in self.arcs if labels[i] < labels[j])

    def materialize(self, limit=10000):
        """One fresh typed path per arc copy. Synthetic immutable leaf identifiers."""
        from guards import Leaf
        if sum(w for i, j, w in self.arcs) > limit:
            raise OverflowError("explicit path budget")
        jobs = [[] for _ in range(self.pins[-1]+1)]
        k = 0
        for i, j, w in self.arcs:
            for _ in range(w):
                k += 1
                path = f'change-{k}'.encode()
                leaf = Leaf(0o100755 if k % 2 else 0o100644, b'payload')
                jobs[i].append((path, None, leaf))
                jobs[j].append((path, leaf, None))
        return jobs


def compile_history(n, constant, terms, width):
    """Compile F=constant+sum w*x_i*x_j; diagonal entries are unary.

    Use common width B > every absolute spin coefficient in 4F including
    the constant. The result charges offset + 4F on canonical schedules.
    """
    if (type(n) is not int or n < 0 or type(constant) is not int
            or type(width) is not int or width <= 0):
        raise ValueError("invalid size, constant or width")
    spin = Counter()
    a, b = n, n+1
    spin[a, b] = 4*constant
    for i, j, w in terms:
        if (any(type(v) is not int for v in (i, j, w))
                or not 0 <= i <= j < n):
            raise ValueError("invalid quadratic term")
        if i == j:
            spin[a, b] += 2*w
            spin[i, a] += 2*w
        else:
            spin[a, b] += w
            spin[i, a] += w
            spin[j, a] += w
            spin[i, j] += w
    if max(map(abs, spin.values())) >= width:
        raise ValueError("insufficient width")
    count = n+2
    literals = 2*count
    p0, p1, p2 = 0, literals+1, 3*literals+2
    x = range(1, p1)
    z = range(p1+1, 2*literals+2)
    y = range(2*literals+2, p2)
    arcs = Counter()
    pairs = count*(count-1)//2
    heavy = 4*width*pairs+1
    for i, j in combinations(range(count), 2):
        for u in (0, 1):
            for v in (0, 1):
                arcs[x[2*i+u], y[2*j+v]] += width+(1 if u == v else -1)*spin[i, j]
    for i in range(count):
        for u in (0, 1):
            arcs[x[2*i+u], y[2*i+1-u]] += heavy
    for i in (a, b):
        arcs[x[2*i], p1] += heavy
    offset = count*heavy+3*width*pairs
    for v in range(literals):
        # Every literal has two external arcs per other spin with total
        # weight 2B and two heavy complement arcs. Anchors may add one.
        fence = 3+2*width*(count-1)+3*heavy
        arcs[p0, z[v]] += fence
        arcs[z[v], p2] += fence
        arcs[x[v], z[v]] += 1
        arcs[z[v], y[v]] += 1
        arcs[x[v], p1] += 1
        arcs[p1, y[v]] += 1
        offset += fence+2
    triples = tuple((i, j, w) for (i, j), w in sorted(arcs.items()))
    return History(n, (p0, p1, p2), triples, offset, 4)
