"""Certify many independent replays by time-stamped pair comparisons."""

from collections import defaultdict
from dataclasses import dataclass

from checkpoints import line


class Groups:
    def __init__(self, k):
        self.parent = list(range(k))

    def root(self, u):
        while self.parent[u] != u:
            self.parent[u] = self.parent[self.parent[u]]
            u = self.parent[u]
        return u

    def join(self, u, v):
        u, v = self.root(u), self.root(v)
        if u == v:
            return False
        self.parent[v] = u
        return True


def _edge(k, u, v):
    if not (type(u) is type(v) is int and 0 <= u < k and 0 <= v < k and u != v):
        raise ValueError("invalid authors")


def check(k, frames, probes):
    """Triples (time, author, author). Return first unproved interval or None."""
    if type(k) is not int or k < 1:
        raise ValueError("author count")
    n = len(frames)
    required = line(frames, [1]*n).kernels
    offers = defaultdict(list)
    for t, u, v in probes:
        _edge(k, u, v)
        if type(t) is not int or not 0 <= t < n:
            raise ValueError("time")
        offers[t].append((t, u, v))
    if k == 1:
        return None
    forest = []
    start = 0
    for a, b in required:
        groups = Groups(k)
        newer = [e for t in range(b, start-1, -1) for e in offers[t]]
        forest = [(t, u, v) for t, u, v in newer+forest if groups.join(u, v)]
        if len(forest) != k-1 or forest[-1][0] < a:
            return a, b
        start = b+1
    return None


@dataclass(frozen=True)
class Strategy:
    probes: tuple
    cost: int


def product_plan(k, frames, times, network):
    """Every listed (u,v,cost) is available at every time with that multiplier."""
    if type(k) is not int or k < 1:
        raise ValueError("author count")
    schedule = line(frames, times)
    groups = Groups(k)
    edges = []
    for u, v, c in sorted(network, key=lambda row: row[2]):
        _edge(k, u, v)
        if type(c) is not int or c < 0:
            raise ValueError("pair price")
        if groups.join(u, v):
            edges.append((u, v, c))
    if schedule.selected and len(edges) < k-1:
        raise ValueError("disconnected")
    return Strategy(tuple((t, u, v) for t in schedule.selected for u, v, c in edges),
                    schedule.cost*sum(c for u, v, c in edges))


def cover_instance(sets, m):
    """Encode a coverable system on range(m). Return k, frames, free and paid."""
    if m < 1 or not sets or set().union(*sets) != set(range(m)):
        raise ValueError("expected coverable system")
    frames = [[] for _ in range(2*m+1)]
    paid = [(m-1, 0, j+1) for j in range(len(sets))]
    free = []
    k = len(sets)+1
    for i in range(m):
        frames[i].append(i)
        frames[i+m+1].append(i)
        yes = [j+1 for j, s in enumerate(sets) if i in s]
        no = [0]+[j+1 for j, s in enumerate(sets) if i not in s]
        for side in [yes, no]:
            for v in side[1:]:
                free.extend([(i, side[0], k), (i+m, k, v)])
                k += 1
    free.extend((2*m, 0, u) for u in range(1, k))
    return k, frames, free, paid
