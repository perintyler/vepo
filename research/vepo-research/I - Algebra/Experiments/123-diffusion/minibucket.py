"""Bounded factor elimination with an exact search over the remaining jobs."""
from itertools import product
from collections import defaultdict, Counter
from math import prod
from dataclasses import dataclass
from backbone import _products
from eliminate import _order

def _get(key, z):
    return tuple((z[i] for i in key))

def _prepare(batch, h, arity, order, work, limit):
    """Split large buckets, storing each relaxed minimum and local excess."""
    rank = {i: j for j, i in enumerate(order)}
    buckets = defaultdict(list)
    for a, b, w in batch.required:
        buckets[min((a, b), key=rank.get)].append(((a, b), {(i, j): w * int(i >= j) for i, j in product(range(h), repeat=2)}))
    steps = []
    low = 0
    split = len(order)
    for i, v in enumerate(order):
        groups = [({v}, [])]
        for scope, t in sorted(buckets.pop(v, []), key=lambda f: -len(f[0])):
            options = [(len(s.union(scope)), j) for j, (s, _) in enumerate(groups) if len(s.union(scope)) <= arity]
            if not options:
                groups.append(({v}, []))
            j = min(options)[1] if options else len(groups) - 1
            groups[j][0].update(scope)
            groups[j][1].append((scope, t))
        if len(groups) > 1:
            split = min(split, i)
        terms = []
        for scope, group in groups:
            boundary = tuple(sorted(scope - {v}, key=rank.get))
            work['table'] += h ** len(scope)
            if work['table'] > limit:
                raise OverflowError('table')
            table = {}
            regrets = {}
            for row in product(range(h), repeat=len(boundary)):
                z = dict(zip(boundary, row))
                values = [0] * h
                for key, t in group:
                    for x in range(h):
                        z[v] = x
                        values[x] += t[_get(key, z)]
                best = min(values)
                table[row] = best
                regrets[row] = tuple((x - best for x in values))
            terms.append((boundary, regrets))
            if boundary:
                buckets[boundary[0]].append((boundary, table))
            else:
                low += table[()]
        steps.append(terms)
    return (low, split, steps)

def _search(h, order, low, split, steps, work, limit):
    """Search backwards, stopping immediately before the first split."""
    best = None
    stack = [(len(order) - 1, low, ())]
    good = []
    while stack:
        i, cost, tail = stack.pop()
        if best is not None and cost > best:
            continue
        if i < split:
            if best is None or cost < best:
                best, good = (cost, [])
            good.append(tail)
            continue
        work['visits'] += h
        if work['visits'] + work['table'] > limit:
            raise OverflowError('visits')
        z = dict(zip(order[i + 1:], tail))
        prices = [cost] * h
        for key, table in steps[i]:
            for j, penalty in enumerate(table[_get(key, z)]):
                prices[j] += penalty
        for j in sorted(range(h), key=prices.__getitem__, reverse=True):
            if best is None or prices[j] <= best:
                stack.append((i - 1, prices[j], (j,) + tail))
    return (best, good)

def _complete(h, order, split, steps, good, work, limit):
    """Keep the surviving suffixes as a relation on their original coordinates."""
    core = order[split:]
    rank = {v: i for i, v in enumerate(order)}
    bags = {split: (core, good)}
    children = defaultdict(list)
    for i in reversed(range(split)):
        boundary, regret = steps[i][0]
        p = min(rank[boundary[0]], split) if boundary else split
        children[p].append(i)
        scope, rows = bags[p]
        parent_index = [scope.index(j) for j in boundary]
        reached = {tuple((t[k] for k in parent_index)) for t in rows}
        ok = [(a, *t) for t in reached for a, c in enumerate(regret[t]) if c == 0]
        bags[i] = ((order[i], *boundary), ok)

    def combine(boxes):
        tables = {}
        for i in range(split + 1):
            scope, rows = bags[i]
            if boxes:
                rows = _products(rows, len(scope), limit - work['local'])
                work['local'] += len(rows)
            out = {}
            cut = 1 if i < split else len(scope)
            for row in rows:
                labels = dict(zip(scope, row))
                key = row[cut:]
                size = prod((a.bit_count() for a in row[:cut])) if boxes else 1
                count = 1
                for j in children[i]:
                    t = _get(bags[j][0][1:], labels)
                    if t not in tables[j]:
                        break
                    a, c, _ = tables[j][t]
                    size *= a
                    count *= c
                else:
                    old, ways, chosen = out.get(key, (0, 0, ()))
                    if size > old:
                        out[key] = (size, count, row[:cut])
                    elif size == old:
                        out[key] = (size, ways + count, min(chosen, row[:cut]))
            tables[i] = out
        size, count, chosen = tables[split][()]
        selected = dict(zip(core, chosen))
        for i in reversed(range(split)):
            scope = bags[i][0]
            selected[scope[0]] = tables[i][_get(scope[1:], selected)][2][0]
        return (size, count, selected)
    _, count, _ = combine(False)
    size, menus, labels = combine(True)
    return (count, size, menus, labels)

@dataclass(frozen=True)
class Optimum:
    worst: int
    count: int
    volume: int
    menus: int
    allowed: tuple
    lower_bound: int
    core: tuple
    survivors: tuple
    candidates: int
    visits: int
    products: int

def optimize(batch, phases, *, arity=6, limit=500000):
    """Use bounded tables and complete the suffix exactly, or raise on overflow."""
    if type(arity) is not int or arity < 2:
        raise ValueError('arity must be at least two')
    if type(phases) is not int or phases < 1 or type(limit) is not int or (limit < 1):
        raise ValueError('invalid budget')
    if phases > limit or (batch.required and phases ** 2 > limit):
        raise OverflowError('phase catalog too large')
    work = Counter()
    order = tuple((i for i, _ in _order(batch)))
    low, split, terms = _prepare(batch, phases, arity, order, work, limit)
    best, good = _search(phases, order, low, split, terms, work, limit)
    count, size, menus, labels = _complete(phases, order, split, terms, good, work, limit)
    allowed = tuple((tuple((i for i in range(phases) if labels[j] >> i & 1)) for j in batch.order))
    return Optimum(batch.minimum + 2 * best, count, size, menus, allowed, batch.minimum + 2 * low, order[split:], tuple(good), work['table'], work['visits'], work['local'])
