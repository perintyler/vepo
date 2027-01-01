"""Exact information needed for optimal deadline prices under future additions."""
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Summary:
    n: int
    q: int
    count: int
    data: tuple

    def __add__(self, other):
        if (self.n, self.q) != (other.n, other.q):
            raise ValueError("different interfaces")
        return Summary(self.n, self.q, self.count+other.count,
                       tuple(x+y for x, y in zip(self.data, other.data, strict=True)))

    def cost(self, h):
        """Evaluate any assignment, even if its extremes occur only on fresh vertices."""
        n, q, d = self.n, self.q, self.data
        if len(h) != n or any(type(t) is not int or not 0 <= t <= q for t in h):
            raise ValueError("invalid assignment")
        base = 2*self.count
        if q == 1:
            return base + sum(x*y for x, y in zip(d+(-sum(d),), h))
        if q == 2:
            out, pairs = d[:n], d[n:]
            pairs += (sum(out)-sum(pairs),)
            # Sum of signed endpoints minus the cut between even and odd levels.
            val = -2*sum(x*y for x, y in zip(out, h))
            for (i, j), w in zip(combinations(range(n), 2), pairs):
                val += w*(h[i]+h[j]-int((h[i]+h[j]) % 2))
            return base + val//2
        return base + sum(w*((h[j]-h[i])//q) for w, (i, j) in
                          zip(d, ((u, v) for u in range(n) for v in range(n) if u != v)))


def _check(n, q):
    if type(n) is not int or type(q) is not int or n < 2 or q < 1:
        raise ValueError("expected at least two regions and positive q")


def probes(n, q):
    """Independent assignments, made observable by pin()."""
    _check(n, q)
    yield (0,)*n
    for i in range(n-1 if q == 1 else n):
        yield tuple(int(u == i) for u in range(n))
    if q == 2:
        for i, j in combinations(range(n), 2):
            if (i, j) != (n-2, n-1):
                yield tuple(int(u == i or u == j) for u in range(n))
    elif q >= 3:
        for i in range(n):
            for j in range(n):
                if i != j and j != (i+1) % n:
                    yield tuple(int(u == i)+2*int(u == j) for u in range(n))


def summarize(n, q, edges):
    """Nonnegative counts keyed by ordered pairs of named regions 0..n-1."""
    _check(n, q)
    m, out, inc = 0, [0]*n, [0]*n
    for (i, j), w in edges.items():
        if not (0 <= i < n and 0 <= j < n) or type(w) is not int or w < 0:
            raise ValueError("invalid bundle")
        m += w
        if i != j:
            out[i] += w
            inc[j] += w
    if q == 1:
        data = tuple(inc[i]-out[i] for i in range(n-1))
    elif q == 2:
        data = tuple(out)+tuple(edges.get((i, j), 0)+edges.get((j, i), 0)
                                for i, j in combinations(range(n), 2)
                                if (i, j) != (n-2, n-1))
    else:
        data = tuple(edges.get((i, j), 0) for i in range(n) for j in range(n) if i != j)
    return Summary(n, q, m, data)


def decode(n, q, answers):
    """Recover a summary from consistent assignment costs in probes order."""
    values = dict(zip(probes(n, q), answers, strict=True))
    base = values[(0,)*n]
    rest = list(values.values())[1:]
    if q == 1:
        data = tuple(x-base for x in rest)
    else:
        out = tuple(base-x for x in rest[:n])
        it = iter(rest[n:])
        if q == 2:
            pairs = tuple(next(it)-base+out[i]+out[j] for i, j in combinations(range(n), 2)
                          if (i, j) != (n-2, n-1))
            data = out+pairs
        else:
            entries = []
            for i in range(n):
                row = {j: next(it)-base+out[i]+out[j] for j in range(n)
                       if j != i and j != (i+1) % n}
                row[(i+1) % n] = out[i]-sum(row.values())
                entries.extend(row[j] for j in sorted(row))
            data = tuple(entries)
    return Summary(n, q, base//2, data)


def pin(h, q, bound):
    """Return extension arcs and their fixed price, excluding ambient local transfers."""
    n = len(h)
    _check(n, q)
    if any(type(k) is not int or not 0 <= k <= q for k in h) or type(bound) is not int or bound < 0:
        raise ValueError("invalid pin")
    w = 2*bound+1
    edges = {(n+i, n+i-1): w for i in range(1, q+1)}
    for v, k in enumerate(h):
        if k < q:
            edges[n+k+1, v] = w
        if k:
            edges[v, n+k-1] = w
    return edges, w*len(edges)


def separate(left, right):
    """Return fresh addition distinguishing the two optimal prices, or None."""
    if (left.n, left.q) != (right.n, right.q):
        raise ValueError("different interfaces")
    for h in probes(left.n, left.q):
        if left.cost(h) != right.cost(h):
            return pin(h, left.q, max(left.count, right.count))[0]
    return None
