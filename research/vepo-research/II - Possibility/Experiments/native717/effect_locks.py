"""Index all combinations of occurrence protections that block repair."""

from collections import Counter

from effect_diagram import EffectDiagram, EMPTY, UNIT
from migration_check import require
from order_blocks import Work


class LockIndex:
    """Reduced ordered Boolean diagram for failure under a given set of locks."""

    def __init__(self, family):
        self.size = len(family.schema)
        self.unique = {}
        self.nodes = [None, None]
        self.memo = {}
        self.work = Work()
        diagram = family.diagram
        bad = {0: 1, 1: 0}
        for n in sorted(diagram.reachable(family.root)):
            i, low, high = diagram.nodes[n]
            a, b = bad[low[0]], bad[high[0]]
            # When unlocked, both branches must fail. A lock excludes high.
            bad[n] = self._make(i, self._both(a, b), a)
        self.root = bad[family.root[0]]
        live = set()
        todo = [self.root]
        while todo:
            n = todo.pop()
            if n >= 2 and n not in live:
                live.add(n)
                todo.extend(self.nodes[n][1:])
        self.live = sorted(live)
        self.variables = sorted({self.nodes[n][0] for n in live})

    def _make(self, i, low, high):
        if low == high:
            return low
        key = i, low, high
        if key not in self.unique:
            self.work.charge("nodes", 1, 40000)
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]

    def _both(self, a, b, depth=0):
        if depth > 400:
            raise OverflowError("lock depth")
        self.work.charge("apply", 1)
        if b < a:
            a, b = b, a
        if a == 0 or a == b:
            return a
        if a == 1:
            return b
        if (a, b) not in self.memo:
            self.work.charge("memo", 1, 80000)
            i, low, high = self.nodes[a]
            j, left, right = self.nodes[b]
            if i < j:
                left = right = b
            if j < i:
                low = high = a
            self.memo[a, b] = self._make(min(i, j), self._both(low, left, depth+1),
                                         self._both(high, right, depth+1))
        return self.memo[a, b]

    def explain(self, locked):
        """Return one shortest blocking subset of locked, or None for feasible."""
        items = tuple(locked)
        require(all(type(i) is int and 0 <= i < self.size for i in items))
        allowed = set(items)
        inf = self.size+1
        distance = {0: inf, 1: 0}
        take = set()
        for n in self.live:
            i, low, high = self.nodes[n]
            distance[n] = distance[low]
            if i in allowed and 1+distance[high] < distance[n]:
                take.add(n)
                distance[n] = 1+distance[high]
        node = self.root
        if distance[node] == inf:
            return None
        result = []
        while node >= 2:
            i, low, high = self.nodes[node]
            if node in take:
                result.append(i)
                node = high
            else:
                node = low
        require(node == 1 and len(result) == distance[self.root])
        return result

    def feasible_count(self):
        """Count successful lock masks over just the variables affecting failure."""
        m = len(self.variables)
        if m > 400:
            raise OverflowError("lock support")
        pos = {v: j for j, v in enumerate(self.variables)}
        index = {0: m, 1: m}
        good = {0: 1, 1: 0}
        for n in self.live:
            i, low, high = self.nodes[n]
            k = index[n] = pos[i]
            good[n] = ((good[low] << (index[low]-k-1))
                       + (good[high] << (index[high]-k-1)))
        return good[self.root]

    def minimal(self):
        """Compile the inclusion-minimal blocking sets with zero fee."""
        diagram = EffectDiagram()
        value = {0: EMPTY, 1: UNIT}
        for n in self.live:
            i, low, high = self.nodes[n]
            value[n] = diagram.choice(value[low], diagram.make(i, EMPTY, value[high]))
        return diagram, value[self.root]

    def histogram(self):
        diagram, root = self.minimal()
        sizes = {0: Counter(), 1: Counter({0: 1})}
        for n in sorted(diagram.reachable(root)):
            _, low, high = diagram.nodes[n]
            a, b = sizes[low[0]], sizes[high[0]]
            self.work.charge("cells", len(a)+len(b), 2000000)
            sizes[n] = a + Counter({k+1: v for k, v in b.items()})
        return dict(sorted(sizes[root[0]].items())), diagram.work
