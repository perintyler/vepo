"""Reduced edge-valued diagrams for pointwise minimum and addition of costs."""

from migration_check import require


# Edge (node, shift). Zero is forbidden. One is the constant zero function.
EMPTY = (0, 0)
UNIT = (1, 0)


def shift(edge, fee):
    node, value = edge
    return (node, value+fee) if node else EMPTY


class Responses:
    """Every nonempty normalized node has global minimum zero."""

    def __init__(self, sequence, work):
        self.order = {i: p for p, i in enumerate(sequence)}
        self.nodes = [None, None]
        self.level = [len(sequence)]*2
        self.unique = {}
        self.memo = {}
        self.work = work

    def make(self, level, low, high):
        if low == high:
            return low
        fee = min(v for n, v in (low, high) if n)
        key = level, shift(low, -fee), shift(high, -fee)
        if key not in self.unique:
            self.work.charge("nodes", 1, 160000)
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
            self.level.append(level)
        return self.unique[key], fee

    def split(self, node, level):
        self.work.charge("split", 1)
        if self.level[node] > level:
            return (node, 0), (node, 0)
        require(self.level[node] == level)
        _, low, high = self.nodes[node]
        return low, high

    def clause(self, row):
        edge = EMPTY
        for t in sorted(row, key=lambda i: -self.order[abs(i)]):
            level = self.order[abs(t)]
            edge = self.make(level, edge, UNIT) if t > 0 else self.make(level, UNIT, edge)
        return edge

    def minimum(self, choices, depth=0):
        """Min of one or two sums. Each choice is (list of edges, extra price)."""
        if depth > 400:
            raise OverflowError("response depth")
        self.work.charge("minimum", 1)
        alternatives = []
        for edges, price in choices:
            self.work.charge("terms", len(edges))
            if any(not n for n, _ in edges):
                continue
            offset = price + sum(f for _, f in edges)
            nodes = tuple(sorted(n for n, _ in edges if n != 1))
            alternatives.append((offset, nodes))
        if not alternatives:
            return EMPTY
        alternatives.sort()
        if len(alternatives) == 2 and alternatives[0][1] == alternatives[1][1]:
            alternatives.pop()
        base, first = alternatives[0]
        if not first:
            return 1, base
        if len(alternatives) == 1 and len(first) == 1:
            return first[0], base

        key = tuple((f-base, nodes) for f, nodes in alternatives)
        if key not in self.memo:
            self.work.charge("memo", 1, 260000)
            self.work.charge("cells", sum(2+len(ns) for _, ns in key), 2000000)
            level = min(self.level[n] for _, ns in key for n in ns)
            left, right = [], []
            for price, nodes in key:
                pairs = [self.split(n, level) for n in nodes]
                left.append(([a for a, _ in pairs], price))
                right.append(([b for _, b in pairs], price))
            self.memo[key] = self.make(level, self.minimum(left, depth+1),
                                      self.minimum(right, depth+1))
        return shift(self.memo[key], base)
