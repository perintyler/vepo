"""Optional cost reduction for an already feasible precedence order."""

from collections import Counter, defaultdict

from migration_check import require
from splice_proof import files
from visit_proof import components


def condense(G, blocks, L, w, *, width=8):
    """Merge strongly connected components and reject excess file load."""
    cc = components(G, w)
    ids = {i: min(row) for row in cc for i in row}
    rows = {min(row): set().union(*(blocks[i] for i in row)) for row in cc}
    if any((files(s, L) > width for s in rows.values())):
        return None
    H = {i: set() for i in rows}
    for i, N in G.items():
        H[ids[i]].update((ids[j] for j in N if ids[i] != ids[j]))
    return (H, rows)


def tie(G, L, w, *, width=8):
    """Attempt all-or-nothing ties for each file, retaining rejected file IDs."""
    initial = condense(G, {v: {v} for v in G}, L, w, width=width)
    if initial is None:
        return None
    G, rows = initial
    groups = defaultdict(list)
    for v in sorted(L):
        for f in L[v]:
            groups[f].append(v)
    bad = []
    for f in sorted(groups, key=lambda f: (len(groups[f]), f)):
        if len(groups[f]) < 2:
            continue
        ids = {i: v for v, r in rows.items() for i in r}
        merge = sorted({ids[i] for i in groups[f]})
        if len(merge) < 2:
            continue
        w.charge('ties', 2 * len(merge), 2000000)
        H = {v: set(S) for v, S in G.items()}
        for x in merge[1:]:
            H[x].add(merge[0])
            H[merge[0]].add(x)
        z = condense(H, rows, L, w, width=width)
        if z:
            G, rows = z
        else:
            bad.append(f)
    return (G, rows, bad)


def pack(G, rows, L, w, *, width=8):
    """Add ready components while their combined file sets fit the batch."""
    labels = {v: set().union(*(L[x] for x in S)) for v, S in rows.items()}
    succ = Counter((i for r in G.values() for i in r))
    todo = set(G)
    result = []
    while todo:
        F = set()
        D = set()
        while todo:
            w.charge('scan', len(todo))
            candidates = [v for v in todo if len(F | labels[v]) <= width and (not G[v] & todo)]
            if not candidates:
                break
            v = max(candidates, key=lambda i: (not labels[i] - F, len(labels[i] & F), succ[i], len(labels[i]), -i))
            todo.remove(v)
            D.update(rows[v])
            F.update(labels[v])
        require(D)
        result.append(D)
    return result


def sequential(P, L):
    out = []
    for D in P:
        if out and files(out[-1] | D, L) <= 8:
            out[-1] |= D
        else:
            out.append(set(D))
    return out


def cost(P, L):
    return (len(P), sum((files(r, L) for r in P)))


def closure(G, w):
    """Compute the two reflexive reachability maps on the condensation DAG."""
    cc = components(G, w)
    require(len(cc) == len(G))
    order = [r[0] for r in cc]
    up = {i: {i} for i in G}
    dn = {i: {i} for i in G}
    for i in order:
        for j in G[i]:
            w.charge('union', len(up[i]))
            up[j].update(up[i])
    for i in reversed(order):
        for j in G[i]:
            w.charge('union', len(dn[j]))
            dn[i].update(dn[j])
    return (order, up, dn)


def partial(G, rows, L, bad, w, *, width=8):
    """Contract a subset only when its entire order interval fits."""
    for f in bad:
        closed = set()
        while True:
            old = {i for i, r in rows.items() if not closed & r and any((f in L[v] for v in r))}
            if len(old) <= 1:
                break
            order, up, dn = closure(G, w)
            selected = set()
            left = set()
            right = set()
            for x in order:
                if x not in old:
                    continue
                w.charge('trial', 1, 1000000)
                a, b = (left | up[x], right | dn[x])
                w.charge('probes', len(a) + len(b))
                if files(set.union(*(rows[y] for y in a & b)), L) <= width:
                    left, right = (a, b)
                    selected.add(x)
            require(selected)
            expected = set.union(*(rows[y] for y in left & right))
            closed.update(expected)
            if len(selected) > 1:
                H = {v: set(S) for v, S in G.items()}
                v = min(selected)
                for x in selected - {v}:
                    H[v].add(x)
                    H[x].add(v)
                G, rows = condense(H, rows, L, w, width=width)
                require(rows[min(left & right)] == expected)
    return (G, rows)
