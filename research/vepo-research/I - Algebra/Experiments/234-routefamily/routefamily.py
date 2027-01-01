"""Antichains of path costs valued in transitively closed precedence."""
from collections import defaultdict

from consider import contains, generators, insert
from rechain import chain
from unorder import Result


def prune(front, q, jumps):
    if any(contains(q, x) for x in front):
        return
    for x in list(front):
        if contains(x, q):
            del front[x]
    front[q] = jumps


def families(base, owners, seq, r, budget):
    """Actual paths use foreign covers and local jumps only."""
    links = defaultdict(list)
    for i, j in r.foreign:
        links[owners[i]].append((i, j))
    rows = []
    work = 0
    keep = set(r.foreign)
    for u, v in generators(base):
        if owners[u] == owners[v] or (u, v) in keep:
            continue
        front = defaultdict(dict)
        front[u][base] = ()
        for a in seq:
            if a not in front or a == v:
                continue
            options = [(i, j) for i, j in links[owners[a]] if r.order[v] >> j & 1
                       and r.order[i] >> a & 1]
            if owners[a] == owners[v]:
                options.append((v, v))
            for i, j in options:
                for q, jumps in front[a].items():
                    work += 1
                    if work > budget:
                        raise OverflowError("route transitions")
                    add = () if a == i else ((a, i),)
                    prune(front[j], insert(q, add), jumps+add)
        assert front[v]
        rows.append(tuple(front[v].values()))
    return sorted(rows, key=len), work


def relax(down, owners, seq, limit=20000, budget=100000):
    base = tuple(down)
    r = chain(base, owners, seq)
    parents = [[] for _ in seq]
    for i, j in generators(base):
        parents[j].append(i)
    initial = sum(v.bit_count() for v in base)

    def score(q, edges):
        lengths = [0]*len(base)
        for i, j in edges:
            parents[j].append(i)
        for j in seq:
            lengths[j] = 1+max((lengths[i] for i in parents[j]), default=0)
        for i, j in edges:
            parents[j].pop()
        return max(lengths, default=0), sum(x.bit_count() for x in q)-initial

    result = r.order
    best = score(result, r.local)
    seen = set()

    def visit(q, edges):
        nonlocal result, best
        if q in seen:
            return
        if len(seen) >= limit:
            raise OverflowError("state count")
        seen.add(q)
        now = score(q, edges)
        if now >= best:
            return
        for row in rows:
            if any(all(q[j] >> i & 1 for i, j in jumps) for jumps in row):
                continue
            children = {}
            for jumps in row:
                prune(children, insert(q, jumps), jumps)
            for x in sorted(children, key=lambda z: sum(m.bit_count() for m in z)):
                visit(x, edges+children[x])
            return
        best, result = now, q

    work = budget+1
    try:
        rows, work = families(base, owners, seq, r, budget)
        visit(base, ())
    except OverflowError:
        return Result(result, *best, len(seen), work, False)
    return Result(result, *best, len(seen), work, True)
