"""Recover optimal schedules from sufficiently tight local prices."""

from collections import defaultdict
from dataclasses import dataclass

from prices import check


@dataclass(frozen=True)
class Filter:
    price: int
    slack: int
    ceiling: int
    exact: bool
    domains: tuple
    pairs: dict

    def accepts(self, x):
        return (len(x) == len(self.domains)
                and all(a in d for a, d in zip(x, self.domains))
                and all((x[i], x[j]) in r for (i, j), r in self.pairs.items()))


def recover(costs, edges, x, scale, prices):
    rows = tuple(map(tuple, costs))
    edges = tuple(map(tuple, edges))
    prices = tuple(map(tuple, prices))
    r = check(rows, edges, x, scale, prices)
    if not r.certified:
        raise ValueError("uncertified schedule")
    s = r.slack
    domains = [{k for k, v in enumerate(row) if v <= s} for row in r.unary]
    gaps = defaultdict(lambda: defaultdict(int))
    for (i, j, w), row, offset in zip(edges, prices, r.offsets):
        f = (0,)+row
        for a in domains[i]:
            for b in domains[j]:
                if a <= b:
                    gaps[i, j][a, b] += scale*w*(a < b)+f[a]-f[b]-offset
    changed = True
    while changed:
        changed = False
        for (i, j), g in gaps.items():
            keep = [(a, b) for (a, b), v in g.items()
                    if a in domains[i] and b in domains[j]
                    and v+r.unary[i][a]+r.unary[j][b] <= s]
            u = {a for a, b in keep}
            v = {b for a, b in keep}
            changed |= (u != domains[i] or v != domains[j])
            domains[i], domains[j] = u, v
    ceiling = sum(max(row[k] for k in d) for row, d in zip(r.unary, domains))
    pairs = {}
    for (i, j), g in gaps.items():
        keep = frozenset((a, b) for (a, b), v in g.items()
                         if a in domains[i] and b in domains[j]
                         and v+r.unary[i][a]+r.unary[j][b] <= s)
        ceiling += max(g[t] for t in keep)
        if len(keep) < len(domains[i])*len(domains[j]):
            pairs[i, j] = keep
    return Filter(r.price, s, ceiling, ceiling < s+scale,
                  tuple(tuple(sorted(d)) for d in domains), pairs)


@dataclass(frozen=True)
class Autonomy:
    schedules: int
    volume: int
    largest: int
    menus: tuple
    tested: int


def autonomy(kernel, limit=500000):
    """Enumerate all products inside each nontrivial connected component.

    Singleton menus also count all individual schedules. Limit applies
    to visited products per component. Unconstrained jobs are analytic.
    """
    from itertools import combinations, product
    from math import prod
    if not kernel.exact:
        raise ValueError("filter could include suboptimal schedules")
    adjacency = defaultdict(set)
    for i, j in kernel.pairs:
        adjacency[i].add(j)
        adjacency[j].add(i)
    menus = list(kernel.domains)
    unseen = set(adjacency)
    volume = schedules = prod(len(d) for i, d in enumerate(menus) if i not in unseen)
    largest = 1
    tested = 0
    while unseen:
        todo = [min(unseen)]
        component = set()
        while todo:
            i = todo.pop()
            if i in unseen:
                unseen.remove(i)
                component.add(i)
                todo.extend(adjacency[i])
        jobs = sorted(component)
        if prod((1 << len(menus[i]))-1 for i in jobs) > limit:
            raise OverflowError("menu product cap")
        pools = [[row for k in range(1, len(menus[i])+1)
                  for row in combinations(menus[i], k)] for i in jobs]
        rules = [(i, j, pairs) for (i, j), pairs in kernel.pairs.items()
                 if i in component]
        best = count = ways = 0
        for candidate in product(*pools):
            tested += 1
            m = dict(zip(jobs, candidate))
            if any((a, b) not in pairs for i, j, pairs in rules
                   for a in m[i] for b in m[j]):
                continue
            size = prod(map(len, candidate))
            ways += size == 1
            if size > best:
                best, count = size, 0
                selected = candidate
            count += size == best
        for i, row in zip(jobs, selected):
            menus[i] = row
        volume *= best
        schedules *= ways
        largest *= count
    return Autonomy(schedules, volume, largest, tuple(menus), tested)
