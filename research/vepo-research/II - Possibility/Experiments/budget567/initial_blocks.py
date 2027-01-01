"""Condition a resource block and carry exact signed distance tables through it.

An entry maps h to (least reduced cost, multiplicity, flip mask).
Terms are (signed conjunction, reference presence, distance change, cost change).
A changed presence charges both changes. Never prune by distance inside a block.
"""

from itertools import product

from attached_inverse import satisfies
from attached_rules import TRUE
from migration_check import require
from preference_cores import simplify_units


def add(T, h, v, n, y, w):
    found = T.get(h)
    if found is None:
        w.charge('live', 1, 400000)
        w['peak'] = max(w['peak'], w['live'])
        w.charge('entries', 1)
    if found is None or found[0] > v:
        T[h] = (v, n, y)
    elif found[0] == v:
        T[h] = (v, n + found[1], min(y, found[2]))


def merge(A, B, w):
    w.charge('combine', len(A) * len(B))
    T = {}
    for h, (v, n, y) in A.items():
        for k, (u, m, z) in B.items():
            add(T, h + k, v + u, n * m, y | z, w)
    return T


def solve(V, C, T, x, w, depth=0, incoming=None):
    """Extend each incoming state exactly once per feasible assignment."""
    if incoming is None:
        incoming = {0: (0, 1, 0)}
        w.charge('live', 1, 400000)
    w.charge('states', 1, 400000)
    w['depth'] = max(depth, w['depth'])
    z = simplify_units(C, w)
    if z is None:
        return {}
    pins, R = z
    V = V - set(map(abs, pins))

    # Charge newly determined terms once, then remove them from child scopes.
    L = []
    h = v = 0
    y = sum(1 << abs(i) for i in pins if x[abs(i)] != (i > 0))
    pins.add(TRUE)
    for lits, b, k, u in T:
        w.charge('scope', len(lits))
        off = any(-i in pins for i in lits)
        rest = tuple(i for i in lits if i not in pins)
        if off or not rest:
            if off == b:
                h += k
                v += u
        else:
            require(all(abs(i) in V for i in rest))
            L.append((rest, b, k, u))
    if not V:
        return merge(incoming, {h: (v, 1, y)}, w)

    # Independent components compose as transformations of the same table.
    adj, groups = components(V, R, L)
    if len(groups) > 1:
        result = merge(incoming, {h: (v, 1, y)}, w)
        for G in sorted(groups, key=len, reverse=True):
            rows = [c for c in R if abs(c[0]) in G]
            terms = [t for t in L if abs(t[0][0]) in G]
            updated = solve(G, rows, terms, x, w, depth, result)
            w['live'] -= len(result)
            result = updated
            if not result:
                break
        return result
    A = {}
    if len(V) <= 6:
        w.charge('small', 1 << len(V), 400000)
        for vals in product((False, True), repeat=len(V)):
            a = dict(zip(V, vals))
            if not all(satisfies(row, a) for row in R):
                continue
            j = h
            s = v
            g = y
            for lits, b, k, u in L:
                if all(a[abs(t)] == (t > 0) for t in lits) != b:
                    j += k
                    s += u
            for i, t in a.items():
                if t != x[i]:
                    g |= 1 << i
            add(A, j, s, 1, g, w)
        result = merge(incoming, A, w)
        w['live'] -= len(A)
        return result

    # The two choices partition completions. Both start from the incoming table.
    i = min(V, key=lambda i: (-len(adj[i]), i))
    w['branches'] += 1
    for lit in (i, -i):
        table = solve(V, R + [(lit,)], L, x, w, depth + 1, incoming)
        for k, (u, m, g) in table.items():
            add(A, h + k, v + u, m, y | g, w)
        w['live'] -= len(table)
        del table
    return A


def components(V, R, L):
    adj = {i: set() for i in V}
    for row in R + [q[0] for q in L]:
        S = set(map(abs, row))
        for i in S:
            adj[i].update(S - {i})
    groups = []
    remain = set(V)
    while remain:
        Q = [min(remain)]
        remain.remove(Q[0])
        for i in Q:
            for j in sorted(adj[i] & remain):
                remain.remove(j)
                Q.append(j)
        groups.append(set(Q))
    return (adj, groups)


def blocks(window, work):
    """Partition the remaining variables using hard clauses and all joint terms."""
    variables = window.variables
    terms = []
    for j, (_, _, r, g, _, _) in enumerate(window.response.problem.chunks):
        free = tuple(i for i in (r, g) if abs(i) in variables)
        if not free:
            continue
        fixed = window.fixed
        if any(abs(i) in fixed and fixed[abs(i)] != (i > 0) for i in (r, g)):
            continue
        require(-TRUE not in (r, g))
        terms.append((free, window.present[j], window.distance[j], window.change[j]))

    _, groups = components(variables, window.rows, terms)
    for group in sorted(groups, key=len, reverse=True):
        work.charge("partition", len(window.rows)+len(terms))
        local = [t for t in terms if abs(t[0][0]) in group]
        rows = [c for c in window.rows if abs(c[0]) in group]
        work["largest"] = max(work["largest"], len(group))
        work["blocks"] += 1
        table = solve(group, rows, local, window.x, work)
        require(table[0][0] == 0 and all(v >= 0 for v, _, _ in table.values()))
        yield table
        work["live"] -= len(table) + 1
        del table
