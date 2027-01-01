"""Intersect guarded outputs with legal inputs and certify the whole translation."""

from collections import Counter
from functools import cache

from caller_diagrams import inverter
from guarded_reach import Diagram
from migration_check import require


def relation(source, target, weights, solution, work):
    """Keep the source node for action lookup and the restricted node for legality."""
    costs, (bias, root), guards, rules = solution
    order = source.order
    domain = Diagram(len(order))
    invert = inverter(domain)
    graph = [(0, ())]
    ids = {}

    @cache
    def copy(dag, u):
        if u < 2:
            return u
        i, lo, hi = dag.nodes[u]
        return domain.make(i, copy(dag, lo), copy(dag, hi))

    @cache
    def visit(p, q, condition, price):
        if p == 1:
            require(q == condition == 1 and price == 0)
            return 0, 0, Counter({0: 1})
        work.charge("verify", 1, 200000)
        i, lo, hi = source.dag.nodes[p]
        j, low, high = target.dag.nodes[q]
        k, left, right = costs[price]
        level, zero, one = domain.nodes[condition]
        require(i == j == level <= k)
        if i < k:
            left = right = (0, price)
        edges = []
        totals = Counter()
        excess = set()
        for flag, (child, allowed, edge) in enumerate(((lo, zero, left), (hi, one, right))):
            if not allowed:
                continue
            guard = copy(guards, rules[p, q, flag])
            require(domain.nodes[guard][0] > i)
            for take, (dest, test) in enumerate(((low, invert(guard)), (high, guard))):
                suffix = domain.apply(allowed, test)
                if not suffix:
                    continue
                require(dest and child)
                state, delta, hist = visit(child, dest, suffix, edge[1])
                charge = weights[order[i-1]] if flag != take else 0
                excess.add(delta + charge - edge[0])
                edges.append((flag, take, state))
                for n, count in hist.items():
                    totals[n+charge] += count
        # Every legal path here shares the same accumulated offset difference.
        require(len(excess) == 1)
        work.charge("hist", len(totals), 2000000)
        key = order[i-1], tuple(edges)
        if key not in ids:
            work.charge("states", 1, 200000)
            work.charge("arcs", len(edges), 2000000)
            ids[key] = len(graph)
            graph.append(key)
        return ids[key], excess.pop(), totals

    try:
        start = copy(source.dag, source.root)
        state, delta, counts = visit(source.root, target.root, start, root)
        require(delta == bias and sum(counts.values()) == source.total)
        work["nodes"] = len(domain.nodes)
        work["apply"] = len(domain.ops)
        return (graph, state), counts
    finally:
        for f in (visit, copy, invert):
            f.cache_clear()
