"""Exact positive hitting sets and a checked bound on total preference loss."""

from collections import defaultdict
from functools import cache
from math import prod

from migration_check import require
from ordinal_diagram import compile_index, min_fill
from preference_cores import conflict, discover, simplify_units


def hit(cores, W, w):
    """Return minimum weight, multiplicity and one witness for nonempty cores."""
    require(all(v > 0 for v in W))
    require(all(c and len(c) == len(set(c)) for c in cores))
    require(all(0 <= j < len(W) for c in cores for j in c))

    @cache
    def visit(Q):
        w.charge('states', 1, 400000)
        if not Q:
            return (0, 1, ())
        incident = defaultdict(list)
        for j, c in enumerate(Q):
            w.charge('literals', len(c))
            for i in c:
                incident[i].append(j)
        remain = set(range(len(Q)))
        components = []
        while remain:
            todo = [min(remain)]
            remain.remove(todo[0])
            for j in todo:
                for i in Q[j]:
                    w.charge("links", len(incident[i]))
                    for k in incident[i]:
                        if k in remain:
                            remain.remove(k)
                            todo.append(k)
            components.append(tuple(Q[j] for j in sorted(todo)))
        if len(components) > 1:
            z = [visit(c) for c in components]
            return (sum(v for v, _, _ in z), prod(k for _, k, _ in z),
                    tuple(sorted(i for _, _, y in z for i in y)))
        if len(Q) == 1:
            v = min(W[i] for i in Q[0])
            opts = [i for i in Q[0] if W[i] == v]
            return (v, len(opts), (opts[0],))
        # Partition covers by paying or forbidding a high-degree preference.
        i = min(incident, key=lambda i: (-len(incident[i]), W[i], i))
        v, n, y = visit(tuple(c for c in Q if i not in c))
        v += W[i]
        if (i,) in Q:
            return (v, n, tuple(sorted(y + (i,))))
        b, k, z = visit(tuple(sorted({tuple(j for j in c if j != i) for c in Q})))
        if b < v:
            return (b, k, z)
        return (v, n + (k if v == b else 0), tuple(sorted(y + (i,))))

    result = visit(tuple(sorted(tuple(sorted(c)) for c in cores)))
    visit.cache_clear()
    return result


def refine(C, T, W, w):
    """Learn until no propagation conflict remains. Attainment needs a separate check."""
    require(len(T) == len(W))
    groups = discover(C, T, list(range(len(T))), w)
    for iteration in range(251):
        v, n, y = hit(groups, W, w)
        S = set(y)
        unpaid = [j for j in range(len(T)) if j not in S]
        z = conflict(C, T, unpaid, w)
        if z is None:
            for group in groups:
                require(S.intersection(group))
                require(simplify_units(C + [c for j in group for c in T[j]], w) is None)
            require(sum(W[j] for j in y) == v)
            return (groups, v, n, y)
        for i in sorted(z):
            if i in z:
                small = conflict(C, T, sorted(z - {i}), w)
                if small is not None:
                    z = small
        require(z and (not z.intersection(S)))
        groups.append(sorted(z))
    raise OverflowError('conflicts')


def extensions(M, C, T, y, w):
    """Count every extension of the unpaid preferences using a decision diagram."""
    K = C + [c for j, t in enumerate(T) if j not in y for c in t]
    pins, R = simplify_units(K, w)
    fixed = {abs(i): i > 0 for i in pins}
    free = set(M) - fixed.keys()
    graph = {i: set() for i in free}
    for c in R:
        S = set(map(abs, c))
        w.charge("edges_checked", len(S)**2)
        for i in S:
            graph[i].update(S - {i})
    o, _ = min_fill(graph, w)
    return fixed, compile_index(free, R, o, w)


def certify(variables, clauses, prefs, weights, work):
    groups, loss, ways, paid = refine(clauses, prefs, weights, work)
    if ways != 1:
        raise ValueError("multiple minimum covers")
    fixed, index = extensions(variables, clauses, prefs, paid, work)
    if not index[0]:
        raise ValueError("lower bound unattained")
    return groups, loss, paid, fixed, index
