"""Compile a signed sum of Boolean roots into a scalar edge-valued diagram."""

from collections import defaultdict
from functools import cache

from affine_sweep import bits
from guarded_reach import Diagram
from migration_check import require


def ordering(dag, prices, work):
    """Split high-degree vertices first, then finish each residual component."""
    graph = defaultdict(set)
    for u in prices:
        scope = set(bits(dag.supports[u]))
        work.charge("scope", len(scope)**2)
        for i in scope:
            graph[i].update(scope - {i})

    def visit(left):
        groups = []
        while left:
            q = [min(left)]
            left.remove(q[0])
            for i in q:
                new = graph[i] & left
                left -= new
                q.extend(new)
            groups.append(set(q))
        for group in sorted(groups, key=len):
            work.charge("rank", len(group)**2)
            top = max(group, key=lambda i: (len(graph[i] & group), -i))
            group.remove(top)
            yield top
            yield from visit(group)

    return list(visit(set(graph)))


def reorder(dag, prices, order, work):
    """Rebuild Shannon expansions in the new caller order."""
    new = Diagram(len(order))
    rank = {j: i for i, j in enumerate(order, 1)}

    @cache
    def convert(u):
        if u < 2:
            return u
        i, lo, hi = dag.nodes[u]
        k = rank[i-1]
        low = new.apply(new.literal(-k), convert(lo))
        high = new.apply(new.literal(k), convert(hi))
        return new.apply(low, high, True)

    roots = {convert(u): a for u, a in sorted(prices.items())}
    require(len(roots) == len(prices))
    work["reordered"] = len(new.nodes)
    work["apply"] = len(new.ops)
    convert.cache_clear()
    return new, roots


def transitions(dag, prices, work):
    """One active bit per undecided term, with separate labels for shared roots."""
    tests = defaultdict(int)
    edges = []
    initial = 0
    for root, amount in prices.items():
        @cache
        def encode(u):
            if u < 2:
                return 0, u * amount
            i, lo, hi = dag.nodes[u]
            pair = encode(lo), encode(hi)
            work.charge("labels", 1, 12288)
            bit = 1 << len(edges)
            edges.append(pair)
            tests[i] |= bit
            return bit, 0

        initial |= encode(root)[0]
        encode.cache_clear()
    return tests, edges, initial


class Scalar:
    """Low edges cost zero. Each high edge stores a signed increment."""

    def __init__(self, dag, prices, base, work):
        self.n = dag.n
        self.nodes = [None]
        base += prices.get(1, 0)
        terms = {u: a for u, a in prices.items() if u >= 2 and a}
        order = ordering(dag, terms, work)
        new, roots = reorder(dag, terms, order, work)
        tests, edges, initial = transitions(new, roots, work)
        unique = {}

        @cache
        def solve(i, state):
            if not state:
                return 0, 0
            require(i <= len(order))
            work.charge("states", 1, 150000)
            work.charge("key_bytes", (state.bit_length() + 7) // 8)
            changing = state & tests[i]
            if not changing:
                return solve(i+1, state)
            work.charge("advance", changing.bit_count())
            m = n = state ^ changing
            a = b = 0
            for j in bits(changing):
                (lbit, x), (hbit, y) = edges[j]
                m |= lbit
                n |= hbit
                a += x
                b += y
            c, lo = solve(i+1, m)
            d, hi = solve(i+1, n)
            delta = b + d - a - c
            if hi == lo and not delta:
                return a+c, lo
            key = order[i-1], lo, hi, delta
            if key not in unique:
                work.charge("decisions", 1, 150000)
                unique[key] = len(self.nodes)
                self.nodes.append(key)
            return a+c, unique[key]

        offset, self.root = solve(1, initial)
        self.base = base + offset
        solve.cache_clear()

    def evaluate(self, mask):
        total = self.base
        u = self.root
        while u:
            j, lo, hi, delta = self.nodes[u]
            if mask >> j & 1:
                total += delta
                u = hi
            else:
                u = lo
        return total

    def choose(self, rewards, required, scale=1):
        """Credit all rewards first and refund the low branches. Keep skipped bits."""
        require(len(rewards) == self.n and all(r >= 0 for r in rewards))
        require(0 <= required < 1 << self.n and scale > 0)
        answers = [(0, 0)]
        for j, lo, hi, delta in self.nodes[1:]:
            a, x = answers[lo]
            b, y = answers[hi]
            if required >> j & 1 or b + scale*delta <= a + rewards[j]:
                answers.append((b + scale*delta, y))
            else:
                answers.append((a + rewards[j], x | (1 << j)))
        value, excluded = answers[self.root]
        return scale*self.base + value - sum(rewards), ((1 << self.n)-1) ^ excluded
