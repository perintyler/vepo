"""Boolean decision diagrams for exact lookup reach and trace multiplicity."""

from collections import deque
from functools import cache, reduce
from operator import or_

from products import bits


def digit(i):
    """File digits start at one. Nodes and graph vertices start at zero."""
    return 1 << (i - 1)


def labels(mask):
    return tuple(b.bit_length() for b in bits(mask))


def union(values):
    return reduce(or_, values, 0)


class Diagram:
    """One variable order with reduced nodes, unique table and memoized Apply."""

    def __init__(self, n):
        self.n = n
        self.nodes = [(n+1, 0, 0), (n+1, 1, 1)]
        self.unique = {}
        self.ops = {}
        self.supports = [0, 0]
        self.visits = 0
        self.states = 0

    def charge(self, k):
        self.visits += k
        if self.visits > 8_000_000:
            raise OverflowError("edge budget")

    def make(self, i, lo, hi):
        if lo == hi:
            return lo
        key = i, lo, hi
        if key not in self.unique:
            if len(self.nodes) >= 150_000:
                raise OverflowError("node budget")
            assert 1 <= i < min(self.nodes[lo][0], self.nodes[hi][0])
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
            self.supports.append(digit(i) | self.supports[lo] | self.supports[hi])
        return self.unique[key]

    def literal(self, signed):
        if not signed:
            return 1
        return self.make(abs(signed), int(signed < 0), int(signed > 0))

    def apply(self, a, b, either=False):
        if a > b:
            a, b = b, a
        if a == b:
            return a
        if a < 2:
            return a if bool(a) == either else b
        key = a, b, either
        if key not in self.ops:
            i, x, y = self.nodes[a]
            j, s, t = self.nodes[b]
            if i < j:
                s = t = b
            elif i > j:
                x = y = a
            node = self.make(min(i, j), self.apply(x, s, either), self.apply(y, t, either))
            if len(self.ops) >= 400_000:
                raise OverflowError("Apply budget")
            self.ops[key] = node
        return self.ops[key]

    def cube(self, fixed, value):
        node = 1
        for i in reversed(labels(fixed)):
            node = self.make(i, 0, node) if value & digit(i) else self.make(i, node, 0)
        return node

    def solve(self, graph, initial):
        """Propagate predicates along literal-guarded arcs to a least fixed point."""
        live = initial.copy()
        done = [0] * len(graph)
        urgent = deque()
        queue = deque(i for i, x in enumerate(live) if x)
        while urgent or queue:
            u = (urgent or queue).popleft()
            if done[u] == live[u]:
                continue
            src = done[u] = live[u]
            self.charge(len(graph[u]))
            for v, t in graph[u]:
                if live[v] == 1:
                    continue
                value = self.apply(live[v], self.apply(src, self.literal(t)), True)
                if value != live[v]:
                    live[v] = value
                    (urgent if value == 1 else queue).append(v)
        return live

    def reveals(self, root, graph, masks):
        seed = [0] * len(graph)
        seed[root] = 1
        reach = self.solve(graph, seed)
        result = [0] * self.n
        for z, mask in zip(reach, masks, strict=True):
            for i in labels(mask):
                result[i-1] = self.apply(result[i-1], z, True)
        return result, reach

    def exceptions(self, graph, masks, primary, reach):
        """For each start B and file j compute B_reads(j) AND NOT A_reads(j)."""
        reverse = [[] for _ in graph]
        for u, edges in enumerate(graph):
            self.charge(len(edges))
            if reach[u] != 1:
                for v, t in edges:
                    if reach[v] != 1:
                        reverse[v].append((u, t))

        @cache
        def negate(node):
            if node < 2:
                return 1 - node
            i, lo, hi = self.nodes[node]
            return self.make(i, negate(lo), negate(hi))

        diff = [{} for _ in graph]
        for i, val in enumerate(primary, 1):
            if val == 1:
                continue
            seed = [negate(val) if digit(i) & mask else 0 for mask in masks]
            for u, node in enumerate(self.solve(reverse, seed)):
                if node:
                    diff[u][digit(i)] = node
        return diff

    def moment(self, nodes, condition=1, fixed_count=0):
        """E[2^number_revealed * condition] / 2^fixed_count, exact integer."""
        @cache
        def visit(terms, guard):
            self.states += 1
            if self.states > 75_000:
                raise OverflowError("moment budget")
            if not guard:
                return 0
            if not terms and guard == 1:
                return 1 << self.n
            i = min(self.nodes[t][0] for t in (*terms, guard))

            def branch(t, side):
                return self.nodes[t][side] if self.nodes[t][0] == i else t

            total = sum(scale([branch(t, side) for t in terms], branch(guard, side))
                        for side in (1, 2))
            assert not total % 2
            return total // 2

        def scale(terms, guard):
            # Multiplicity matters even for identical indicators.
            return visit(tuple(sorted(t for t in terms if t > 1)), guard) << terms.count(1)

        count, rem = divmod(scale(list(nodes), condition), 1 << (self.n + fixed_count))
        assert not rem
        return count


def clamp(d, graph, fixed, value):
    result = []
    for edges in graph:
        d.charge(len(edges))
        row = []
        for v, t in edges:
            if not t or not fixed & digit(abs(t)):
                row.append((v, t))
            elif bool(value & digit(abs(t))) == (t > 0):
                row.append((v, 0))
        result.append(row)
    return result


def guarded_graph(ids, rows, variables):
    """Compress two endpoint answer tables to bit supports and guarded calls."""
    pos = {p: i for i, p in enumerate(variables, 1)}
    graph, masks = [], []
    for bit in sorted(rows):
        arcs = set()
        mask = 0
        for p, values in rows[bit].items():
            old, new = values[0], values[-1]
            if old[0] != new[0]:
                mask |= digit(pos[p])
            else:
                assert old[1] == new[1]
            a, b = old[1], new[1]
            for target in bits(a | b):
                t = 0 if a & b & target else pos[p] * (1 if b & target else -1)
                arcs.add((target.bit_length()-1, t))
        graph.append(sorted(arcs))
        masks.append(mask)
    return {name: v.bit_length()-1 for name, v in ids.items()}, graph, masks
