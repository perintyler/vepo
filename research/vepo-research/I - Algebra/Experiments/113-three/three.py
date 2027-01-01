"""Exact comparison planning with multiple independently varying prices."""

from collections import defaultdict
from dataclasses import dataclass, replace
from functools import cache
from itertools import groupby
from operator import itemgetter

from orbit import alignments
from reprice import _Forest, _hierarchy
from surgery import Index


def _reduce(state):
    # Keep a single physical representative per maximal nonempty effect.
    unique = {}
    for e, effect in state:
        if effect:
            unique.setdefault(effect, e)
    return tuple(sorted((e, s) for s, e in unique.items()
                        if not any(s < t for t in unique)))


def _contract(state, chosen):
    redirect = {(j, b): a for j, a, b in chosen}
    def shrink(effect):
        out = set()
        for j, a, b in effect:
            x = redirect.get((j, a), a)
            y = redirect.get((j, b), b)
            if x != y:
                out.add((j, min(x, y), max(x, y)))
        return frozenset(out)
    return _reduce((e, shrink(s)) for e, s in state)


def _cover(tables, greedy):
    effects = defaultdict(set)
    for j, table in enumerate(tables):
        for e, (a, b, _) in table.items():
            effects[e].add((j, min(a, b), max(a, b)))

    @cache
    def solve(state):
        if not state:
            return ()
        if greedy:
            e, s = max(state, key=lambda pair: len(pair[1]))
            return (e,) + solve(_contract(state, s))
        incident = defaultdict(list)
        for e, s in state:
            for j, a, b in sorted(s):
                incident[j, a].append((e, s))
                incident[j, b].append((e, s))
        branch = min(incident.values(), key=len)
        return min(((e,) + solve(_contract(state, s)) for e, s in branch), key=len)

    result = solve(_reduce((e, frozenset(s)) for e, s in sorted(effects.items())))
    solve.cache_clear()
    return result


def comparisons(indices, *, greedy=False):
    """Return (physical i, physical j, tuple of optional ranks) rows."""
    indices = tuple(indices)
    if not indices:
        return ()
    n = indices[0].slots
    if any(z.slots != n for z in indices):
        raise ValueError("inconsistent storage")
    # Buy identical initial batches once. Never cut through a batch.
    prefix = []
    batches = [groupby(z.edges, itemgetter(2)) for z in indices]
    for layer in zip(*batches):
        rows = [tuple(batch) for _, batch in layer]
        if any(row != rows[0] for row in rows):
            break
        prefix.extend(rows[0])
    forest = _Forest()
    for a, b, rank in prefix:
        forest.add(a, b, rank)
    ids = {}
    pos = [ids.setdefault(forest.root(i), len(ids)) for i in range(n)]
    reps = tuple(ids)
    def quotient(z):
        edges = tuple((pos[a], pos[b], k) for a, b, k in z.edges[len(prefix):])
        return replace(z, slots=len(reps), edges=edges)
    tables = [_hierarchy(quotient(z)) for z in indices]
    out = [(i, j, (k,) * len(indices)) for i, j, k in prefix]
    for i, j in _cover(tables, greedy):
        ranks = tuple(t[i, j][2] if (i, j) in t else None for t in tables)
        out.append((reps[i], reps[j], ranks))
    return tuple(out)


@dataclass(frozen=True)
class Menu:
    orders: tuple
    probes: tuple
    fixed: tuple
    variable: frozenset

    def evaluate(self, equal):
        first = [z.length_failure for z in self.orders]
        for a, b, ranks in self.probes:
            if not equal(a, b):
                for j, k in enumerate(ranks):
                    if k is not None and (first[j] is None or first[j] > k):
                        first[j] = k
        return tuple(z.probes[k] for z, k in zip(self.orders, first) if k is not None)

    def lookup(self, winners, prices):
        if prices.keys() != self.variable or any(type(v) is not int for v in prices.values()):
            raise ValueError("supply all variable prices")
        def score(mask):
            cost = sum(prices.get(i, c) for i, c in self.fixed if i in mask)
            key = sum(1 << j for j, (i, c) in enumerate(self.fixed) if i in mask)
            return cost, key, mask
        best = min(map(score, winners), default=None)
        return None if best is None else (best[0], best[2])


def compile_menu(first, second, masks, costs, variable, *, storage=None, greedy=False):
    """Small explicit menus, integer prices. Exact mode is exponential."""
    p, q = tuple(map(tuple, first)), tuple(map(tuple, second))
    variable = frozenset(variable)
    for stage in p + q:
        if len(stage) not in (1, 3) or (len(stage) == 3 and stage[0] not in costs):
            raise ValueError("invalid stage")
        if any(type(d) is not int or d < 0 for d in (stage if len(stage) == 1 else stage[1:])):
            raise ValueError("invalid lengths")
    if not variable <= costs.keys() or any(type(v) is not int for v in costs.values()):
        raise ValueError("invalid prices")
    n, tests = alignments(p, q, map(frozenset, masks))
    if storage is None:
        storage = range(n)
    else:
        storage = tuple(storage)
        if (len(storage) != n or any(type(i) is not int for i in storage)
                or set(storage) != set(range(len(set(storage))))):
            raise ValueError("expected dense storage map")
        n = len(set(storage))
    groups = defaultdict(list)
    flags = {i: 1 << j for j, i in enumerate(costs)}
    for mask in tests:
        if not mask <= costs.keys():
            raise ValueError("invalid assignment")
        groups[mask & variable].append((sum(costs[i] for i in mask - variable),
                                        sum(flags[i] for i in mask), mask))
    orders = []
    for rows in groups.values():
        forest = _Forest()
        probes, edges = [], []
        stop = None
        for _, _, mask in sorted(rows):
            k = len(probes)
            probes.append(mask)
            if tests[mask] is None:
                stop = k
                break
            for a, b, width in tests[mask]:
                for j in range(width):
                    x, y = storage[a + j], storage[b + j]
                    if forest.add(x, y, k):
                        edges.append((x, y, k))
        orders.append(Index(n, tuple(probes), tuple(edges), stop))
    return Menu(tuple(orders), comparisons(orders, greedy=greedy), tuple(costs.items()), variable)
