'Pinned observer simplifications and per-file injectivity tests.'

from collections import defaultdict

from migration_check import require
from visit_proof import reachable


def reduce_clauses(V, C, w):
    """Reduce binary reachability and remove subsumed literals on a DAG."""
    G = {v: set() for v in V}
    for c in C:
        if len(c) == 2:
            require(c[0] < 0 < c[1])
            G[-c[0]].add(c[1])
    R = reachable(G, w)
    out = set()
    for i, Y in G.items():
        for j in Y:
            require(i not in R[j])
            if not any((j in R[k] for k in Y if k != j)):
                out.add((-i, j))
    for c in C:
        if len(c) == 2:
            continue
        w.charge('clean', len(c) ** 2)
        minus = {-x for x in c if x < 0}
        plus = {x for x in c if x > 0}
        if any((R[i] & plus for i in minus)):
            continue
        row = [-i for i in minus if not any((i in R[j] for j in minus if j != i))]
        row.extend((i for i in plus if not R[i] & plus - {i}))
        require(min(row) < 0 < max(row))
        out.add(tuple(sorted(row)))
    return tuple(sorted(out))


def simplify(C, path, w):
    """Return forced literals and the remaining clauses on a feasible path."""
    R = C
    fixed = set()
    pending = set(path)
    while pending:
        fixed.update(pending)
        require(not any((-v in fixed for v in fixed)))
        out = set()
        pending = set()
        for c in R:
            w.charge('propagate', len(c))
            T = set(c)
            if T & fixed:
                continue
            r = tuple((x for x in c if -x not in fixed))
            require(r)
            if len(r) == 1:
                pending.add(r[0])
            else:
                out.add(r)
        R = tuple(sorted(out))
    return (fixed, R)


def parity_nullity(S, w):
    """Rank deficiency of optional line counts over the two-element field."""
    coeff = defaultdict(int)
    n = 0
    for g, b in S:
        if g:
            require(b.endswith(b'\n'))
            for line in b.split(b'\n')[:-1]:
                w.charge('rows', 1)
                coeff[line] ^= 1 << n
            n += 1
    basis = {}
    for a in coeff.values():
        while a:
            w.charge('pivot', 1)
            i = a.bit_length()
            if i not in basis:
                basis[i] = a
                break
            a ^= basis[i]
    return n - len(basis)


def collide(S, w):
    """Match two independently selected row streams and detect ambiguity."""
    rows = []
    skip = {}
    label = {}
    require(len({abs(i) for i, b in S if i}) == sum((i != 0 for i, b in S)))
    for g, b in S:
        require(b.endswith(b'\n'))
        i = len(rows)
        rows.extend(b.split(b'\n')[:-1])
        if g:
            skip[i] = len(rows)
            label[i] = g
    n = len(rows)
    start = (0, 0, False)
    todo = [start]
    via = {start: None}

    def push(q):
        w.charge('steps', 1)
        if q not in via:
            w.charge('states', 1)
            if len(via) >= 500000:
                raise OverflowError('pairs')
            via[q] = curr
            todo.append(q)
    while todo:
        curr = todo.pop()
        i, j, d = curr
        if d and i == j == n:
            A = set()
            B = set()
            while curr != start:
                i, j, d = curr
                curr = via[curr]
                a, b, _ = curr
                if i > a and j > b:
                    if a in label:
                        A.add(label[a])
                    if b in label:
                        B.add(label[b])

            def buf(Y):
                return b''.join((b for g, b in S if not g or g in Y))
            require(A != B and buf(A) == buf(B))
            return (sorted(A - B), sorted(B - A))
        if i in skip:
            push((skip[i], j, d))
        if j in skip:
            push((i, skip[j], d))
        if i < n and j < n and (rows[i] == rows[j]):
            push((i + 1, j + 1, d or i != j))
    return None
