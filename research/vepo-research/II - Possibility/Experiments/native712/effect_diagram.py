"""Zero-suppressed sets of occurrence changes with minimum Hamming fees on edges."""

from migration_check import require
from order_blocks import Work


EMPTY = (0, 0)
UNIT = (1, 0)  # Only the empty set, at zero fee.


def shift(edge, fee):
    return (edge[0], edge[1]+fee) if edge[0] else EMPTY


class EffectDiagram:
    """An edge is a node index and an additive fee. A skipped ID is absent."""

    def __init__(self):
        self.work = Work()
        self.nodes = [None, None]
        self.sizes = [0, 1]
        self.unique = {}
        self.memo = {}

    def top(self, edge):
        return self.nodes[edge[0]][0] if edge[0] >= 2 else float("inf")

    def split(self, edge, pivot):
        if self.top(edge) > pivot:
            return edge, EMPTY
        j, low, high = self.nodes[edge[0]]
        require(j == pivot)
        return shift(low, edge[1]), shift(high, edge[1])

    def make(self, pivot, low, high):
        if not high[0]:
            return low
        require(0 <= pivot < min(self.top(low), self.top(high)))
        # Pull the minimum finite fee onto the incoming edge.
        fee = min(low[1], high[1]) if low[0] else high[1]
        node = (pivot, shift(low, -fee), shift(high, -fee))
        if node not in self.unique:
            self.work.charge("nodes", 1, 40000)
            self.unique[node] = len(self.nodes)
            self.nodes.append(node)
            self.sizes.append(self.sizes[low[0]] + self.sizes[high[0]])
        return self.unique[node], fee

    def singleton(self, changes, fee):
        edge = shift(UNIT, fee)
        for j in sorted(changes, reverse=True):
            edge = self.make(j, EMPTY, edge)
        return edge

    def product(self, a, b):
        """Union disjoint sets of IDs and add their fees."""
        return self._apply("product", a, b, 0)

    def choice(self, a, b):
        """Take the minimum per set, then discard sets dominated by proper subsets."""
        edge = self._apply("min", a, b, 0)
        return self._apply("reduce", edge, EMPTY, 0)

    def _apply(self, op, a, b, depth):
        if depth > 400:
            raise OverflowError("effect recursion")
        self.work.charge("apply", 1)
        if not a[0]:
            return b if op == "min" else EMPTY
        if op == "reduce":
            if a[0] == 1:
                return a
            offset = a[1]
            a = (a[0], 0)
        elif op == "product":
            if not b[0]:
                return EMPTY
            if a[0] == 1:
                return shift(b, a[1])
            if b[0] == 1:
                return shift(a, b[1])
            offset = a[1]+b[1]
            a, b = (a[0], 0), (b[0], 0)
        else:
            if not b[0]:
                return a
            if op == "min" and a[0] == b[0]:
                return a[0], min(a[1], b[1])
            if op == "cut" and a[0] == b[0] and b[1] <= a[1]:
                return EMPTY
            if a[0] == b[0] == 1:
                return a
            offset = min(a[1], b[1])
            a, b = shift(a, -offset), shift(b, -offset)
        if op in ("min", "product") and a > b:
            a, b = b, a
        key = op, a, b
        if key in self.memo:
            return shift(self.memo[key], offset)
        pivot = min(self.top(a), self.top(b))
        a0, a1 = self.split(a, pivot)
        b0, b1 = self.split(b, pivot)
        d = depth+1
        if op == "min":
            low = self._apply(op, a0, b0, d)
            high = self._apply(op, a1, b1, d)
        elif op == "product":
            require(not (a1[0] and b1[0]))
            low = self._apply(op, a0, b0, d)
            high = self._apply(op, a1, b0, d) if a1[0] else self._apply(op, a0, b1, d)
        elif op == "reduce":
            low = self._apply(op, a0, EMPTY, d)
            high = self._apply("cut", self._apply(op, a1, EMPTY, d), low, d)
        else:
            # Remove supports in a covered by ANY weakly cheaper subset in b.
            # A low support cannot contain the pivot. A high one can contain either kind.
            require(op == "cut")
            low = self._apply(op, a0, b0, d)
            high = self._apply(op, self._apply(op, a1, b0, d), b1, d)
        self.work.charge("memo", 1, 80000)
        result = self.make(pivot, low, high)
        self.memo[key] = result
        return shift(result, offset)

    def reachable(self, edge):
        pending = [edge[0]]
        seen = set()
        while pending:
            node = pending.pop()
            if node >= 2 and node not in seen:
                seen.add(node)
                _, low, high = self.nodes[node]
                pending.extend((low[0], high[0]))
        return seen

    def select(self, edge, rank):
        require(type(rank) is int and 0 <= rank < self.sizes[edge[0]])
        changes = set()
        while edge[0] != 1:
            i = self.top(edge)
            low, high = self.split(edge, i)
            n = self.sizes[low[0]]
            if rank < n:
                edge = low
            else:
                rank -= n
                changes.add(i)
                edge = high
        return frozenset(changes), edge[1]

    def rank(self, edge, changes):
        rank = 0
        remaining = set(changes)
        while edge[0] >= 2:
            i = self.top(edge)
            low, high = self.split(edge, i)
            if i in remaining:
                remaining.remove(i)
                rank += self.sizes[low[0]]
                edge = high
            else:
                edge = low
        require(not remaining and edge[0] == 1)
        return rank, edge[1]
