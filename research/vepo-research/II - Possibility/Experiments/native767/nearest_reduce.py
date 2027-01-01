"""Simplify projected source constraints while retaining signed inverse maps."""

from collections import defaultdict
from heapq import heappop, heappush

from migration_check import require
from preference_cores import simplify_units


class Infeasible(ValueError):
    """Contradiction proved before diagram compilation."""


class Propagation:
    def __init__(self, rows, work):
        self.work = work
        self.incident = defaultdict(list)
        self.active = set()
        self.units = set()
        for c in rows:
            self.add(frozenset(c))

    def add(self, c):
        if c in self.active:
            return
        self.work.charge("installed", len(c), 2000000)
        self.active.add(c)
        if len(c) == 1:
            self.units.update(c)
        for t in c:
            self.incident[t].append(c)

    def propagate(self, pins):
        todo = list(self.units) + list(pins)
        fixed = set()
        while todo:
            t = todo.pop()
            if t in fixed:
                continue
            if -t in fixed:
                return None
            fixed.add(t)
            for c in self.incident[-t]:
                self.work.charge("prop", len(c))
                if c not in self.active or fixed.intersection(c):
                    continue
                free = [i for i in c if -i not in fixed]
                if not free:
                    return None
                if len(free) == 1:
                    todo.append(free[0])
        return fixed

    def probe(self):
        """Both signs can certify units and equivalences beyond direct propagation."""
        extra = set()
        for i in sorted(set(map(abs, self.incident))):
            a = self.propagate([i])
            b = self.propagate([-i])
            if a is None and b is None:
                raise Infeasible("both signs impossible")
            if a is None or b is None:
                extra.add(frozenset([i if b is None else -i]))
                continue
            for j in a & b:
                extra.add(frozenset([j]))
            for j in a:
                if abs(j) < i and -j in b:
                    extra.update((frozenset([-i, j]), frozenset([i, -j])))
            self.work.charge("probe", len(a)+len(b), 2000000)
        return extra

    def reduce(self):
        """Each redundancy proof must use the clauses still present at deletion."""
        for c in sorted(self.active, key=lambda r: (-len(r), sorted(r))):
            if len(c) <= 1:
                continue
            self.active.remove(c)
            if self.propagate([-t for t in c]) is None:
                self.work.charge("removed", 1)
                continue
            self.active.add(c)
            tail = c
            for t in sorted(c):
                if len(tail) < 3:
                    break
                if self.propagate([-i for i in tail if i != t]) is None:
                    tail = tail - {t}
                    self.work.charge("shortened", 1)
            if c != tail:
                self.active.remove(c)
                self.add(tail)
        return self.active


def representatives(variables, rows, work):
    """Collapse strongly connected components of the binary implication graph."""
    graph = defaultdict(list)
    for c in rows:
        if len(c) == 2:
            a, b = c
            graph[-a].append(b)
            graph[-b].append(a)
    seen = set()
    order = []
    for v in sorted(variables):
        for seed in (v, -v):
            if seed in seen:
                continue
            todo = [(seed, False)]
            while todo:
                i, end = todo.pop()
                if end:
                    order.append(i)
                elif i not in seen:
                    seen.add(i)
                    todo.append((i, True))
                    todo.extend((j, False) for j in graph[i])
                    work.charge("scc", 1+len(graph[i]))
    groups = {}
    for seed in reversed(order):
        if seed in groups:
            continue
        block = {seed}
        todo = [seed]
        while todo:
            i = todo.pop()
            # Contraposition gives reverse adjacency in the same graph.
            for t in graph[-i]:
                if -t not in groups and -t not in block:
                    block.add(-t)
                    todo.append(-t)
        j = min(block, key=abs)
        if -j in block:
            raise Infeasible("contradictory component")
        groups.update(dict.fromkeys(block, j))
    require(all(groups[i] == -groups[-i] for i in variables))
    return groups


def reduce_formula(rows, flags, work):
    """Retain one representative of each visible class, even when free."""
    state = simplify_units(rows, work)
    if state is None:
        raise Infeasible("unit conflict")
    fixed, tail = state
    residual = set(map(frozenset, tail))
    extra = Propagation(residual, work).probe()
    state = simplify_units(residual | extra, work)
    if state is None:
        raise Infeasible("unit conflict")
    more, tail = state
    fixed.update(more)
    flags = flags - set(map(abs, fixed))
    variables = flags | {abs(t) for c in tail for t in c}
    rep = representatives(variables, tail, work)
    dense = {i: j for j, i in enumerate(sorted({abs(rep[i]) for i in variables}), 1)}

    def mapped(t):
        return dense[abs(rep[t])] * (1 if rep[t] > 0 else -1)

    simple = set()
    for c in tail:
        r = frozenset(map(mapped, c))
        if not any(-t in r for t in r):
            simple.add(r)
    expand = {i: mapped(i) for i in variables}
    visible = {abs(mapped(i)) for i in flags}
    return Propagation(simple, work).reduce(), visible, fixed, expand


def members(bits):
    while bits:
        v = bits & -bits
        yield v.bit_length()-1
        bits -= v


def graded_order(rows, visible, expand, work):
    """Eliminate hidden representatives first, with minimum degree within a layer."""
    return elimination_order(rows, visible, expand, work, None)


def elimination_order(rows, visible, expand, work, delay):
    """Only the response histogram supports interleaved elimination."""
    variables = set(map(abs, expand.values()))
    if len(variables) > 16000:
        raise OverflowError("elimination variables")
    adj = dict.fromkeys(variables, 0)
    for c in rows:
        bits = sum(1 << abs(i) for i in c)
        for i in map(abs, c):
            adj[i] |= bits ^ (1 << i)
    work.charge("edges", sum(x.bit_count() for x in adj.values())//2, 2000000)
    heap = []

    def push(i):
        work.charge("heap", 1, 2000000)
        degree = adj[i].bit_count()
        side = int(i in visible)
        priority = (side, degree) if delay is None else (degree+delay*side, side)
        heappush(heap, (priority, degree, i))

    for i in adj:
        push(i)
    seq = []
    while heap:
        _, degree, i = heappop(heap)
        if i not in adj or degree != adj[i].bit_count():
            continue
        neighbors = adj.pop(i)
        seq.append(i)
        work.charge("fill", degree)
        for j in members(neighbors):
            old = adj[j]
            new = (old | neighbors) & ~(1 << i | 1 << j)
            work.charge("edges", (new & ~old & ((1 << j)-1)).bit_count(), 2000000)
            adj[j] = new
            if new.bit_count() != old.bit_count():
                push(j)
    require(len(seq) == len(variables))
    return seq
