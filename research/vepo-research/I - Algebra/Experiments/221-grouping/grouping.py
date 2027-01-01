"""Choose a topological order by merging approval windows into feasible groups."""
from typing import NamedTuple

from channels import Channels
from progress import _bits
from residuals import upsets


def possible(down, group):
    """One nonempty group, no other added constraints."""
    release = closed = 0
    for c, d in group:
        release |= c
    maxima = release
    for i in _bits(release):
        closed |= down[i]
        maxima &= ~(down[i] ^ (1 << i))
    for c, d in group:
        if not d & ~closed:
            maxima &= d
    return bool(maxima)


def peel(up, groups):
    """up contains reflexive transitive successor masks."""
    rules = [[] for _ in up]
    for group in groups:
        if len(group) < 2:
            continue
        release = 0
        for c, d in group:
            release |= c
        for c, d in group:
            for i in _bits(release & ~d):
                rules[i].append(d)
    result = []
    remaining = (1 << len(up))-1
    while remaining:
        prior = remaining
        for i in range(len(up)-1, -1, -1):
            bit = 1 << i
            if up[i] & remaining == bit and all(d & ~remaining for d in rules[i]):
                remaining ^= bit
                result.append(i)
        if remaining == prior:
            return None
    return tuple(reversed(result))


class Result(NamedTuple):
    order: tuple
    price: int
    lower: int
    exact: bool
    probes: int


def optimize(down, teams, trace, limit=20000):
    """Exact when search finishes. If interrupted by probe cap return bounds."""
    base = Channels(down, teams, trace)
    up = upsets(down)
    probes = lower = 0
    best_order = tuple(trace)
    groups = {}
    todo = []
    votes = {ch: tuple(dict.fromkeys((t.direct, t.need) for t in tests))
             for ch, tests in base.tests.items()}

    def cost(seq):
        rank = {v: i for i, v in enumerate(seq)}
        price = 0
        for rows in votes.values():
            windows = sorted((max(rank[v] for v in _bits(d)), max(rank[v] for v in _bits(c)))
                             for c, d in rows)
            last = -1
            for end, start in windows:
                if start > last:
                    price += 1
                    last = end
        return price

    best = cost(trace)

    def probe():
        nonlocal probes
        if probes >= limit:
            raise OverflowError("grouping budget")
        probes += 1

    def search(i, price):
        nonlocal best, best_order
        if price >= best:
            return
        if i == len(todo):
            probe()
            seq = peel(up, (g for gs in groups.values() for g in gs))
            if seq is not None:
                best, best_order = cost(seq), seq
                assert best <= price
            return
        _, ch, row = todo[i]
        parts = groups[ch]
        for g in parts:
            probe()
            if possible(down, g+[row]):
                g.append(row)
                search(i+1, price)
                g.pop()
                if price >= best:
                    return
        if price+1 < best:
            parts.append([row])
            search(i+1, price+1)
            parts.pop()

    try:
        for ch, rows in votes.items():
            compatible = [set() for _ in rows]
            for i, row in enumerate(rows):
                for j in range(i):
                    probe()
                    if possible(down, (row, rows[j])):
                        compatible[i].add(j)
                        compatible[j].add(i)
            clique = set()
            for i in sorted(range(len(rows)), key=lambda h: len(compatible[h])):
                if not compatible[i] & clique:
                    clique.add(i)
                else:
                    todo.append((len(compatible[i]), ch, rows[i]))
            groups[ch] = [[rows[i]] for i in sorted(clique)]
            lower += len(clique)
        todo.sort(key=lambda t: t[0])
        search(0, lower)
        exact = True
    except OverflowError:
        exact = lower == best
    return Result(best_order, best, lower, exact, probes)
