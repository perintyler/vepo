"""Optimize convex prices of ordered phase gaps and certify delegation."""

from collections import Counter
from dataclasses import replace

from lattice import _cut, _literal, checkpoint


def _network(rows, edges, rules):
    sizes = tuple(map(len, rows))
    h = sizes[0] if sizes else 1
    if not h or any(n != h for n in sizes) or any(
            type(c) is not int for row in rows for c in row):
        raise ValueError("expected rectangular nonempty integer rows")

    def node(i, k):
        if (type(i) is not int or not 0 <= i < len(rows)
                or type(k) is not int or not 0 <= k <= h):
            raise ValueError("invalid threshold")
        return _literal(i, k, sizes)

    required = [(node(i, a), node(j, b)) for i, a, j, b in rules]
    reward, penalties = Counter(), []
    for i, row in enumerate(rows):
        for k in range(1, h):
            reward[i, k] = row[k-1] - row[k]
            if k > 1:
                required.append(((i, k), (i, k-1)))

    for i, j, g in edges:
        node(i, 0)
        node(j, 0)
        if len(g) != h or any(type(c) is not int for c in g):
            raise ValueError("invalid gap prices")
        for k in range(1, h):
            a = (i, k)
            required.append((a, (j, k)))
            reward[a] += g[1] - g[0]
            reward[j, k] += g[k-1] - g[k]
            for r in range(k+1, h):
                d = r-k
                weight = g[d-1] + g[d+1] - 2*g[d]
                if weight < 0:
                    raise ValueError("nonconvex gap prices")
                if weight:
                    reward[a] += weight
                    penalties.append((a, (j, r), weight))
    return required, reward, penalties


def convex(costs, gaps, rules=()):
    """Each (i,j,g) orders i before or with j and charges g[x_j-x_i].

    Rows and gap prices all have the same positive length. Signed integer
    unary costs are unrestricted. Extra threshold rules follow lattice.py.
    Return a Lattice describing all optima and largest products or None.
    """
    rows = tuple(map(tuple, costs))
    edges = [(i, j, tuple(g)) for i, j, g in gaps]
    residual = _cut(*_network(rows, edges, rules))
    if residual is None:
        return None
    if not rows:
        return checkpoint([], [])
    h = len(rows[0])

    def decode(a):
        if type(a) is bool:
            return 0, 0 if a else h
        return a

    optimum = checkpoint([[0]*h]*len(rows),
                         [(*decode(a), *decode(b)) for a, b in residual])
    x = [menu[0] for menu in optimum.least]
    total = (sum(row[k] for row, k in zip(rows, x))
             + sum(g[x[j]-x[i]] for i, j, g in edges))
    return replace(optimum, cost=total)


def pinned_split(n, edges):
    """Unit path pairs for a three-pin instance. Input simple undirected graph.

    Jobs in topological order are pin0, X block, pin1, Z block, Y block,
    pin2. Return job count, pinned phases, ordered pairs and offset such
    that the minimum number of splits is offset minus maximum cut.
    """
    edges = tuple(edges)
    degree = Counter(v for pair in edges for v in pair)
    x = range(1, n+1)
    z = range(n+2, 2*n+2)
    y = range(2*n+2, 3*n+2)
    middle, last = n+1, 3*n+2
    pairs = []
    offset = 2*len(edges)
    for v in range(n):
        w = 3+degree[v]
        offset += w+2
        pairs.extend([(0, z[v]), (z[v], last)]*w)
        pairs.extend([(x[v], z[v]), (z[v], y[v]),
                      (x[v], middle), (middle, y[v])])
    for u, v in edges:
        pairs.extend([(x[u], y[v]), (x[v], y[u])])
    return last+1, {0: 0, middle: 1, last: 2}, pairs, offset
