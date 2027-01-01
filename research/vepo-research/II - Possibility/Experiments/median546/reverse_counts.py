"""Recover exact marginals by a downward sweep of the elimination forest."""

from collections import defaultdict
from functools import cache

from migration_check import require


def tree(C, order, w):
    """Rebuild declared scopes, including variables absent from reduced nodes."""
    rank = {i: j for j, i in enumerate(order)}
    bags = [{j} for j in range(len(order))]
    children = [[] for _ in order]
    for c in C:
        S = {rank[abs(i)] for i in c}
        bags[min(S)].update(S)
    for j, B in enumerate(bags):
        w.charge('width', len(B))
        if len(B) > 1:
            p = min(B - {j})
            children[p].append(j)
            bags[p].update(B - {j})
    return (bags, children)


def quotient(f, R, M, w):
    """Outside multiplicity on supported states and zero elsewhere."""

    @cache
    def divide(k, i, l, j):
        w.charge('divide', 1)
        if not k:
            return (0, 0)
        require(l)
        if not j:
            require(k % l == 0)
            return (k // l, i)
        a, b = ((k, i), (l, j))
        t = min(f.nodes[i][0], f.nodes[j][0])
        return f.mk(t, *(divide(*f.branch(a, t, h), *f.branch(b, t, h)) for h in [0, 1]))

    ans = divide(*R, *M)
    divide.cache_clear()
    return ans


def totals(f, joint, B, w):
    pos = {i: j for j, i in enumerate(sorted(B))}

    @cache
    def visit(q):
        w.charge('sum', 1)
        if not q:
            return 1
        i, l, h = f.nodes[q]
        require(i in pos)
        return sum((side(z, pos[i] + 1) for z in [l, h]))

    def side(z, start):
        k, q = z
        nxt = pos[f.nodes[q][0]] if q else len(B)
        return k * visit(q) << (nxt - start)

    a, b = (side(f.branch(joint, min(B), k), 1) for k in (0, 1))
    visit.cache_clear()
    return (a, b)


def cell(f, J, B, h, w):
    """Sum with min(B) and h true. Count only unpinned skipped axes."""
    require(h in B and h != min(B))
    pos = {}
    m = 0
    for v in sorted(B):
        pos[v] = m
        if v not in (min(B), h):
            m += 1

    @cache
    def visit(q):
        w.charge('cells', 1)
        if not q:
            return 1
        i, l, r = f.nodes[q]
        if i in (min(B), h):
            return side(r, pos[i])
        return side(l, pos[i] + 1) + side(r, pos[i] + 1)

    def side(z, start):
        k, q = z
        nxt = pos[f.nodes[q][0]] if q else m
        require(nxt >= start)
        return k * visit(q) << (nxt - start)

    out = side(J, 0)
    visit.cache_clear()
    return out


def joints(C, order, index, w, K):
    """Consume one index and return singleton and requested pair counts."""
    N, A, f = index
    bags, children = tree(C, order, w)
    rank = {i: j for j, i in enumerate(order)}
    queries = defaultdict(list)
    for v in sorted(K):
        queries[min(map(rank.get, v))].append(v)
    require(N)
    f.w = w
    pool = {j: [('pre', edge)] for j, (_, edge) in enumerate(A)}
    A.clear()
    f.collect(pool)
    answer = {}
    for j in reversed(range(len(order))):
        w['step'] = j
        batch = pool.pop(j)
        P = batch[0][1]
        R = batch[1][1] if len(batch) > 1 else (N, 0)
        require((len(batch) == 1) == (len(bags[j]) == 1))
        M = f.remove(P, j)
        Z = quotient(f, R, M, w)
        J = f.apply(True, P, Z)
        a, b = totals(f, J, bags[j], w)
        require(a + b == N)
        answer[order[j]] = b
        for v in queries[j]:
            k = max(map(rank.get, v))
            answer[v] = cell(f, J, bags[j], k, w)
            require(max(0, b + answer[order[k]] - N) <= answer[v] <= min(b, answer[order[k]]))
        for c in children[j]:
            X = J
            for i in sorted(bags[j] - bags[c]):
                X = f.remove(X, i)
            pool[c].append(('separator', X))
        if len(f.nodes) > 95000 or len(f.memo) > 130000:
            f.collect(pool)
    return answer

