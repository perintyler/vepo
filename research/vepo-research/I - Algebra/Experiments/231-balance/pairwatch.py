"""Construct pair-watch biases from incompatible orientation requirements."""
from collections import defaultdict
from typing import NamedTuple

from consider import generators
from progress import _bits


class Policy(NamedTuple):
    pairs: int
    links: int
    cycles: tuple
    fixed: dict

    def twice_saving(self, order):
        rank = {v: i for i, v in enumerate(order)}
        return sum(1 if rank[w] > rank[j if w == i else i] else -1
                   for (i, j), w in self.fixed.items())


def key(i, j):
    return (i, j) if i < j else (j, i)


def policy(down, limit=1000000):
    """Pairs are all incomparable pairs. Pack disjoint contradictory cycles."""
    n = len(down)
    free = [(1 << n)-1 for _ in down]
    for i, bits in enumerate(down):
        free[i] &= ~bits
        for j in _bits(bits):
            free[j] &= ~(1 << i)
    graph = defaultdict(list)
    links = 0
    for x, z in generators(tuple(down)):
        for y in _bits(free[x] & free[z]):
            links += 1
            if links > limit:
                raise OverflowError("forcing links")
            a, b = key(x, y), key(y, z)
            parity = (x < y) ^ (z < y)
            graph[a].append((b, parity, (x, y, z)))
            graph[b].append((a, parity, (x, y, z)))
    # A spanning forest with one parity per vertex. Pack fundamental cycles.
    parent = {}
    color = {}
    depth = {}
    used = set()
    cycles = []
    for root in graph:
        if root in color:
            continue
        color[root] = depth[root] = 0
        queue = [root]
        for a in queue:
            for b, p, link in graph[a]:
                if b not in color:
                    color[b] = color[a] ^ p
                    depth[b] = depth[a]+1
                    parent[b] = (a, link)
                    queue.append(b)
                elif color[b] != color[a] ^ p:
                    path = [link]
                    vertices = {a, b}
                    u, v = a, b
                    while u != v and u not in used and v not in used:
                        if depth[u] < depth[v]:
                            u, v = v, u
                        u, edge = parent[u]
                        vertices.add(u)
                        path.append(edge)
                    if u == v and u not in used:
                        used.update(vertices)
                        cycles.append(tuple(path))
    votes = defaultdict(list)
    for path in cycles:
        for x, y, z in path:
            votes[key(x, y)].append(y)
            votes[key(y, z)].append(z)
    assert all(len(w) == 2 for w in votes.values())
    fixed = {e: i for e, (i, j) in votes.items() if i == j}
    return Policy(sum(x.bit_count() for x in free)//2, links, tuple(cycles), fixed)
