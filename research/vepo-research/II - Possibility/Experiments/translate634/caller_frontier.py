"""Ordered diagrams for ranking inclusion-maximal caller sets."""

from collections import defaultdict
from functools import cache

from caller_diagrams import inverter
from guarded_reach import Diagram
from migration_check import require
from ordinal_diagram import min_fill
from products import bits


def tree_order(weights, edges, work):
    """Keep related groups together by traversing a min-fill elimination tree."""
    graph = {b: set() for b in weights}
    for edge in sorted(set(edges)):
        for b in bits(edge):
            graph[b].update(bits(edge ^ b))
    order, widths = min_fill(graph, work)
    work["width"] = max(widths, default=0)
    rank = {v: i for i, v in enumerate(order)}
    tree = defaultdict(list)
    for v in order:
        neighbors = graph.pop(v)
        parent = min(neighbors, key=rank.get) if neighbors else None
        tree[parent].append(v)
        for y in neighbors:
            graph[y] = (graph[y] | neighbors) - {y, v}

    def visit(v):
        if v is not None:
            yield v
        for child in tree[v]:
            yield from visit(child)

    return tuple(visit(None))


def maximal(dag, order, edges, work):
    rank = {bit: i for i, bit in enumerate(order, 1)}
    buckets = defaultdict(list)
    for edge in edges:
        levels = sorted((rank[b] for b in bits(edge)), reverse=True)
        require(levels)
        root = 0
        for i in levels:
            root = dag.make(i, 1, root)
        buckets[levels[-1]].append(root)

    feasible = 1
    for i in range(len(order), 0, -1):
        term = 1
        for u in buckets[i]:
            term = dag.apply(term, u)
        feasible = dag.apply(feasible, term)
    work["initial"] = len(dag.nodes)
    work["first_apply"] = len(dag.ops)
    dag.ops.clear()
    inv = inverter(dag)

    @cache
    def visit(i, u):
        if not u or i > len(order):
            return u
        work.charge("convert", 1, 200000)
        k, lo, hi = dag.nodes[u]
        if k > i:
            return dag.make(i, 0, visit(i+1, u))
        # A maximal low suffix must have no feasible extension by this bit.
        low = dag.apply(visit(i+1, lo), inv(hi))
        return dag.make(i, low, visit(i+1, hi))

    try:
        return visit(1, feasible)
    finally:
        work["nodes"] = len(dag.nodes)
        work["apply"] = len(dag.ops)
        dag.ops.clear()
        visit.cache_clear()
        inv.cache_clear()


class Frontier:
    """Low-first ordinals. Antichains cannot skip any level on a live path."""

    def __init__(self, order, edges, work):
        self.order = order
        self.domain = sum(order)
        require(len(set(order)) == len(order) and all(b > 0 and b.bit_count() == 1 for b in order))
        self.dag = Diagram(len(order))
        self.root = maximal(self.dag, order, edges, work)
        self.counts = {0: 0, 1: 1}
        require(self.dag.nodes[self.root][0] == 1)
        self.total = self.count(self.root)
        work["reachable"] = len(self.counts)

    def count(self, u):
        if u not in self.counts:
            i, lo, hi = self.dag.nodes[u]
            require(all(not t or self.dag.nodes[t][0] == i+1 for t in (lo, hi)))
            self.counts[u] = self.count(lo) + self.count(hi)
        return self.counts[u]

    def select(self, ordinal):
        if type(ordinal) is not int or not 0 <= ordinal < self.total:
            raise ValueError("ordinal outside maximal caller family")
        value = 0
        u = self.root
        for b in self.order:
            _, lo, hi = self.dag.nodes[u]
            n = self.counts[lo]
            if ordinal < n:
                u = lo
            else:
                value |= b
                ordinal -= n
                u = hi
        require(u == 1 and not ordinal)
        return value

    def rank(self, value):
        if type(value) is not int or value & ~self.domain:
            raise ValueError("invalid caller group mask")
        index = 0
        u = self.root
        for b in self.order:
            _, lo, hi = self.dag.nodes[u]
            if value & b:
                index += self.counts[lo]
                u = hi
            else:
                u = lo
            if not u:
                raise ValueError("input must be a maximal feasible caller set")
        require(u == 1)
        return index
