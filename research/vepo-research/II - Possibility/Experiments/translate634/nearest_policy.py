"""Minimum Hamming cost and an attaining action for every legal source suffix."""

from functools import cache

from guarded_reach import Diagram
from migration_check import require


def synthesize(source, target, weights, work):
    """Build an edge-valued distance diagram and Boolean suffix tests.

    Each decision compares two alternatives on the same source domain.
    A forced input arm can be extended across the impossible half arbitrarily.
    """
    order = source.order
    require(order == target.order and all(weights[b] > 0 for b in order))
    nodes = [(len(order)+1, None, None)]
    span = [0]
    unique = {}
    guards = Diagram(len(order))
    rules = {}

    def make(i, left, right):
        if left == right:
            return left
        bias = min(left[0], right[0])
        a, x = left[0]-bias, left[1]
        b, y = right[0]-bias, right[1]
        key = i, (a, x), (b, y)
        if key not in unique:
            work.charge("distance", 1, 149999)
            unique[key] = len(nodes)
            nodes.append(key)
            span.append(max(a+span[x], b+span[y]))
        return bias, unique[key]

    def align(x, y):
        i, lo, hi = nodes[x]
        j, low, high = nodes[y]
        if i < j:
            low = high = (0, y)
        if j < i:
            lo = hi = (0, x)
        return min(i, j), lo, hi, low, high

    def minimum(left, right):
        (a, x), (b, y) = sorted((left, right))
        if x == y or a + span[x] <= b:
            return a, x
        c, t = merge(x, b-a, y)
        return a+c, t

    @cache
    def merge(x, gap, y):
        work.charge("merge", 1, 400000)
        i, lo, hi, low, high = align(x, y)
        left = minimum(lo, (gap+low[0], low[1]))
        right = minimum(hi, (gap+high[0], high[1]))
        return make(i, left, right)

    @cache
    def less(x, y, gap):
        """Indicator of cost(x) < cost(y) + gap."""
        work.charge("compare", 1, 200000)
        if x == y:
            return int(gap > 0)
        if span[x] < gap:
            return 1
        if span[y] + gap <= 0:
            return 0
        i, lo, hi, low, high = align(x, y)
        left = less(lo[1], low[1], gap+low[0]-lo[0])
        right = less(hi[1], high[1], gap+high[0]-hi[0])
        return guards.make(i, left, right)

    @cache
    def visit(p, q):
        if q == 1:
            require(p == 1)
            return 0, 0
        work.charge("pairs", 1, 200000)
        i, lo, hi = source.dag.nodes[p]
        j, low, high = target.dag.nodes[q]
        require(i == j)

        def action(flag, child):
            def cost(take, dest):
                price, node = visit(child, dest)
                return price + (weights[order[i-1]] if flag != take else 0), node

            work.charge("rules", 1, 2000000)
            if not low or not high:
                take = int(bool(high))
                rules[p, q, flag] = take
                return cost(take, low or high)
            left, right = cost(0, low), cost(1, high)
            # On equal integral costs take the opposite of the observed bit.
            gap = left[0] - right[0] + int(not flag)
            rules[p, q, flag] = less(right[1], left[1], gap)
            return minimum(left, right)

        if not lo:
            return action(1, hi)
        if not hi:
            return action(0, lo)
        return make(i, action(0, lo), action(1, hi))

    try:
        root = visit(source.root, target.root)
        work["guards"] = len(guards.nodes)
        return nodes, root, guards, rules
    finally:
        for f in (visit, less, merge):
            f.cache_clear()
