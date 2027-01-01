"""Minimum records between linear extensions of one finite poset."""
from collections import deque
from typing import NamedTuple

from consider import generators
from progress import _bits
from residuals import upsets


class Pipeline(NamedTuple):
    producer: tuple
    consumer: tuple
    records: tuple


def plan(down):
    """Reflexive transitive predecessor masks. Jobs may have arbitrary labels."""
    n = len(down)
    if not n:
        return Pipeline((), (), ())
    up = upsets(down)
    full = (1 << n)-1
    nexts = [full & ~(down[i] | up[i]) for i in range(n)]
    for i, j in generators(tuple(down)):
        nexts[i] |= 1 << j
    prev = {i: None for i in range(n) if down[i] == 1 << i}
    q = deque(prev)
    while q:
        i = q.popleft()
        if up[i] == 1 << i:
            break
        for j in _bits(nexts[i]):
            if j not in prev:
                prev[j] = i
                q.append(j)
    path = []
    while i is not None:
        path.append(i)
        i = prev[i]
    path.reverse()
    pivot = {v: j for j, v in enumerate(path)}
    bins = [[] for _ in path]
    for j in sorted(range(n), key=lambda x: down[x].bit_count()):
        if j in pivot:
            continue
        rank = max((pivot[i] for i in _bits(down[j]) if i in pivot), default=-1)+1
        bins[rank].append(j)
    a = []
    b = []
    for x, rest in zip(path, bins):
        a.extend(rest)
        a.append(x)
        b.append(x)
        b.extend(rest)
    return Pipeline(tuple(a), tuple(b), tuple(path))


def records(a, b):
    rank = {v: i for i, v in enumerate(a)}
    top = -1
    for x in b:
        if rank[x] > top:
            yield x
            top = rank[x]
