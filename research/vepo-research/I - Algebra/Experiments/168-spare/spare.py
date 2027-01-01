"""Price congruence on a fixed set of names and separation with one spare."""
from itertools import combinations, permutations

from disclose import summarize


def cost(edges, h, q):
    return sum(w*(2+(h[j]-h[i])//q) for (i, j), w in edges.items())


def closed(n, q, edges):
    """Signature for equal prices under additions on the same n names."""
    info = summarize(n, q, edges)
    if n == 2:
        return summarize(n, 1, edges)
    if n > q+1:
        return info
    vertices = range(n)
    if n == 3:
        b = summarize(n, 1, edges).data
        deg = [sum(edges.get((i, j), 0)+edges.get((j, i), 0)
                   for j in vertices if i != j) for i in vertices]
        return b + tuple(4*info.count-x for x in deg)
    ref = edges.get((0, 1), 0)
    scale = n*(n-1)//2 - 1
    return (2*info.count-scale*ref,) + tuple(
        edges.get((i, j), 0)-ref for i, j in permutations(vertices, 2) if (i, j) != (0, 1))


def tests(n, q):
    """O(n²) surjective assignments spanning every price difference."""
    cap = min(n-1, q)
    vertices = range(n)
    if n <= 3:
        if cap == n-1:
            yield from permutations(vertices)
            return
    if cap == 1:
        for i in vertices:
            h = tuple(int(i == j) for j in vertices)
            yield h
            yield tuple(1-v for v in h)
    elif cap == n-1:
        for i, j in combinations(vertices, 2):
            rest = [k for k in vertices if k not in (i, j)]
            for a, b in ((1, 2), (2, 1), (0, cap)):
                h = [0]*n
                h[i], h[j] = a, b
                for k, t in zip(rest, (x for x in vertices if x not in (a, b))):
                    h[k] = t
                yield tuple(h)
    elif cap == 2:
        for i, j in permutations(vertices, 2):
            h = [0]*n
            h[j] = 1
            h[next(k for k in vertices if k not in (i, j))] = 2
            for t in range(3):
                h[i] = t
                yield tuple(h)
    else:
        for i in vertices:
            a, b, c, *others = [k for k in vertices if k != i]
            pairs = [(b, c)]
            for u in (b, c, *others):
                pairs.extend(((a, u), (u, a)))
            for j, k in pairs:
                h = [0]*n
                h[j], h[k] = 1, 2
                rest = [v for v in vertices if v not in (i, j, k)]
                for v, level in zip(rest, (0, *range(3, cap+1))):
                    h[v] = level
                for t in (0, 1, 2):
                    h[i] = t
                    yield tuple(h)


def expose(h, bound):
    """Force a surjective effective assignment using existing names."""
    top = max(h)
    rep = {v: i for i, v in enumerate(h)}
    if top < 1 or set(rep) != set(range(top+1)):
        raise ValueError("expected surjection")
    arcs = {(rep[t], rep[t-1]) for t in range(1, top+1)}
    for i, v in enumerate(h):
        if v < top:
            arcs.add((rep[v+1], i))
        if v:
            arcs.add((i, rep[v-1]))
    return {e: 2*bound+1 for e in sorted(arcs)}


def witness(n, q, x, y, spare=True):
    """Return (region count, separating extension) or None for equality."""
    for r in range(n, n+1+int(spare)):
        if closed(r, q, x) == closed(r, q, y):
            continue
        for h in tests(r, q):
            k = min(r-1, q)
            if cost(x, h, k) != cost(y, h, k):
                return r, expose(h, max(sum(x.values()), sum(y.values())))
        raise AssertionError("separating family incomplete")
    return None
