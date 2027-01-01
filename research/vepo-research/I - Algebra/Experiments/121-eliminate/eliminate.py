"""Independent phase menus and exact optimality tables for visibility batches."""

from dataclasses import dataclass
from itertools import combinations, product
from math import lcm


def _order(batch):
    graph = {i: set() for i in batch.order}
    for a, b, _ in batch.required:
        graph[a].add(b)
        graph[b].add(a)
    def score(i):
        row = graph[i]
        missing = sum(b not in graph[a] for a, b in combinations(row, 2))
        return missing, len(row), i
    while graph:
        v = min(graph, key=score)
        row = graph.pop(v)
        for i in row:
            graph[i].remove(v)
            graph[i].update(row - {i})
        yield v, tuple(sorted(row))


@dataclass(frozen=True)
class Step:
    job: int
    boundary: tuple
    # Row major in the listed boundary order. Entries hold scaled loss,
    # volume, count of optimal assignments, and one minimizing label.
    rows: tuple


@dataclass(frozen=True)
class Policy:
    worst: int
    volume: int
    count: int
    allowed: tuple
    tables: tuple
    candidates: int
    width: int


def _index(order, labels, radix):
    k = 0
    for i in order:
        k = radix*k + labels[i]
    return k


def solve(batch, phases, *, menus=False, limit=500_000):
    """Exact robust phases. With menus=True maximize independent choice volume.

    allowed is aligned with batch.order. All phase numbers are zero based.
    limit bounds candidate rows, not time, bytes or input size.
    """
    if type(phases) is not int or phases < 1 or type(limit) is not int or limit < 0:
        raise ValueError("invalid budget")
    if not batch.order:
        return Policy(batch.minimum, 1, 1, (), (), 0, 0)
    if phases > limit or (menus and phases > limit.bit_length()):
        raise OverflowError("phase catalog too large")
    radix = (1 << phases) - 1 if menus else phases
    order = tuple(_order(batch))
    candidates = sum(radix**(1+len(s)) for _, s in order)
    if candidates > limit:
        raise OverflowError("candidate limit")
    if menus:
        catalog = [tuple(i for i in range(phases) if mask >> i & 1)
                   for mask in range(1, radix+1)]
        scale = lcm(*range(1, phases+1)) ** 2
    else:
        catalog = [(i,) for i in range(phases)]
        scale = 1
    losses = {}
    def loss(i, j):
        if (i, j) not in losses:
            a, b = catalog[i], catalog[j]
            count = sum(x >= y for x in a for y in b)
            losses[i, j] = count * scale // (len(a)*len(b))
        return losses[i, j]
    rank = {i: k for k, (i, _) in enumerate(order)}
    local = {v: [] for v in rank}
    children = {v: [] for v in rank}
    for a, b, w in batch.required:
        local[min((a, b), key=rank.get)].append((a, b, w))
    total, volume, count = 0, 1, 1
    tables = []
    for v, boundary in order:
        table = []
        for row in product(range(radix), repeat=len(boundary)):
            labels = dict(zip(boundary, row))
            best = None
            for i in range(radix):
                labels[v] = i
                price = sum(w * loss(labels[a], labels[b]) for a, b, w in local[v])
                size = len(catalog[i])
                ways = 1
                for child in children[v]:
                    p, s, c, _ = child.rows[_index(child.boundary, labels, radix)]
                    price += p
                    size *= s
                    ways *= c
                key = price, -size
                if best is None or key < best:
                    best, ties, label = key, ways, i
                elif key == best:
                    ties += ways
            table.append((best[0], -best[1], ties, label))
        step = Step(v, boundary, tuple(table))
        tables.append(step)
        if boundary:
            children[min(boundary, key=rank.get)].append(step)
        else:
            p, s, c, _ = table[0]
            total += p
            volume *= s
            count *= c
    if total % scale:
        raise AssertionError("minimum expectation must be integral")
    labels = {}
    for step in reversed(tables):
        labels[step.job] = step.rows[_index(step.boundary, labels, radix)][3]
    allowed = tuple(catalog[labels[i]] for i in batch.order)
    return Policy(batch.minimum + 2*(total//scale), volume, count, allowed,
                  tuple(tables), candidates, max(len(s) for _, s in order))


def verify(batch, phases, policy, *, menus=False, limit=500_000):
    """Deterministic replay of all tables. Same computational cost as construction."""
    return solve(batch, phases, menus=menus, limit=limit) == policy
