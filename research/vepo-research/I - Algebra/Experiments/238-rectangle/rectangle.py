"""Exact minimum height with at most one approval in one-way workflows."""
from typing import NamedTuple

from consider import generators, insert
from residuals import upsets


class Answer(NamedTuple):
    height: int
    order: tuple
    edges: tuple
    checks: int


def one(down, owners):
    base = tuple(down)
    n = len(base)
    if len(owners) != n or not set(owners) <= {0, 1}:
        raise ValueError("binary teams")
    pred = [[] for _ in base]
    after = [[] for _ in base]
    edges = set()
    for i, j in generators(base):
        if owners[i] == owners[j]:
            pred[j].append(i)
            after[i].append(j)
        elif owners[i]:
            raise ValueError("requires one-way dependencies")
        else:
            edges.add((i, j))
    seq = sorted(range(n), key=lambda i: base[i].bit_count())
    depth = [0]*n
    tail = [0]*n
    for i in seq:
        depth[i] = 1+max((depth[j] for j in pred[i]), default=0)
    for i in reversed(seq):
        tail[i] = 1+max((tail[j] for j in after[i]), default=0)
    local = max(depth, default=0)
    if not edges:
        return Answer(local, base, (), 0)
    up = upsets(base)
    sources = {i for i, j in edges}
    targets = {j for i, j in edges}
    left = sum(1 << i for i in sources)
    right = sum(1 << j for j in targets)
    a = sorted(i for i in sources if up[i] & left == 1 << i)
    b = sorted(j for j in targets if base[j] & right == 1 << j)
    head = max(depth[i] for i in a)
    end = max(tail[j] for j in b)
    best = n+1
    checks = 0
    best_edges = None
    for u in a:
        for v in b:
            if (u, v) not in edges:
                continue
            for p in sorted({0, *(depth[i] for i in a if i != u)}):
                keep = {i for i in a if depth[i] > p} | {u}
                for q in sorted({0, *(tail[j] for j in b if j != v)}):
                    height = max(local, p+tail[u], q+depth[v],
                                 max(head, p+1)+max(end, q+1))
                    if height >= best:
                        continue
                    checks += 1
                    stay = {j for j in b if tail[j] > q} | {v}
                    if all((i, j) in edges for i in keep for j in stay):
                        best = height
                        best_edges = tuple([(i, u) for i in a if i not in keep]
                                           + [(v, j) for j in b if j not in stay])
    if best_edges is None:
        return None
    return Answer(best, insert(base, best_edges), best_edges, checks)
