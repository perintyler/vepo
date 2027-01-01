"""Minimum foreign covers between two arbitrary one-way workflows."""
from collections import deque

from consider import generators
from rungs import Pipeline


def solve(down, teams):
    """Reflexive predecessor masks. Owner 0 produces, 1 consumes."""
    if len(teams) != len(down) or not set(teams) <= {0, 1}:
        raise ValueError("binary owners")
    edges = [(i, j) for i, j in generators(tuple(down)) if teams[i] != teams[j]]
    if any(teams[i] for i, j in edges):
        raise ValueError("requires one-way dependencies")

    def before(x, y):
        return x != y and down[y] >> x & 1

    above = {i: sum(1 << h for h, (a, b) in enumerate(edges) if before(i, a))
             for i in {x for x, y in edges}}
    below = {j: sum(1 << h for h, (a, b) in enumerate(edges) if before(b, j))
             for j in {y for x, y in edges}}
    prev = {e: None for e in edges if not below[e[1]]}
    queue = deque(prev)
    path = []
    while queue:
        e = queue.popleft()
        if not above[e[0]]:
            while e is not None:
                path.append(e)
                e = prev[e]
            path.reverse()
            break
        for f in edges:
            if f not in prev and not above[e[0]] & below[f[1]]:
                prev[f] = e
                queue.append(f)
    assert path or not edges

    def arrange(t):
        anchors = {e[t]: i for i, e in enumerate(path)}
        assert len(anchors) == len(path)
        slots = [[] for _ in range(2*len(path)+1)]
        for x in sorted(range(len(down)), key=lambda i: down[i].bit_count()):
            if teams[x] != t:
                continue
            if x in anchors:
                slot = 2*anchors[x]+1
            elif t:
                slot = 2*min((i for y, i in anchors.items() if before(x, y)),
                             default=len(path))
            else:
                slot = 2*max((i+1 for y, i in anchors.items() if before(y, x)),
                             default=0)
            slots[slot].append(x)
        return tuple(x for s in slots for x in s)

    return Pipeline(arrange(0), arrange(1), tuple(path))
