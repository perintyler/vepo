"""Symbolic reachability for a conditional component of a monotone edit path."""

from functools import cache

from migration_check import require
from route_components import Route


class Image:
    """Reduced ordered BDD with immutable context variables after moving bits."""

    def __init__(self, bits, local, weights, cap, work):
        context = sorted(set().union(*(t for _, _, t in local)))
        if len(bits)+len(context) > 256 or cap > 64:
            raise OverflowError("image scope")
        self.work, self.cap = work, cap
        self.ids = bits+context
        self.pos = {i: j for j, i in enumerate(self.ids)}
        self.cost = [weights[i] for i in bits]+[cap+1]*len(context)
        size = len(self.ids)
        self.nodes = [(size, 0, 0), (size, 1, 1)]
        self.pool = {}
        self.memo = {}
        legal = 1
        for retiring, arriving, exterior in local:
            values = {self.pos[i]: i in retiring for i in retiring | arriving | exterior}
            legal = self.apply("diff", legal, self.cube(values))
        self.legal = legal
        first = self.cube({i: False for i in range(len(bits))})
        require(self.apply("and", first, legal) == first)
        self.layers = [first]
        for _ in range(len(bits)+1):
            current = self.layers[-1]
            after = self.apply("and", self.up(current, cap), legal)
            if current == after:
                return
            self.layers.append(after)
        raise ValueError("monotone image did not stabilize")

    def node(self, i, low, high):
        if low == high:
            return low
        require(i < min(self.nodes[low][0], self.nodes[high][0]))
        key = i, low, high
        if key not in self.pool:
            self.work.charge("live", 1)
            if len(self.nodes) >= 160000:
                raise OverflowError("image nodes")
            self.pool[key] = len(self.nodes)
            self.nodes.append(key)
        return self.pool[key]

    def save(self, key, root):
        if len(self.memo) >= 500000:
            raise OverflowError("image memo")
        self.work.charge("image_entries", 1)
        self.memo[key] = root

    def apply(self, op, x, y):
        self.work.charge("apply", 1)
        if op != "diff" and x > y:
            x, y = y, x
        if op == "and":
            if not x or x == y:
                return x
            if x == 1:
                return y
        elif op == "or":
            if not x:
                return y
            if x == 1 or x == y:
                return x
        else:
            require(op == "diff")
            if not x or x == y or y == 1:
                return 0
            if not y:
                return x
        key = op, x, y
        if key not in self.memo:
            i, a, b = self.nodes[x]
            j, c, d = self.nodes[y]
            if i > j:
                a = b = x
            if j > i:
                c = d = y
            low = self.apply(op, a, c)
            high = self.apply(op, b, d)
            self.save(key, self.node(min(i, j), low, high))
        return self.memo[key]

    def up(self, root, budget):
        """At most budget. A skipped variable can always match the destination for free."""
        self.work.charge("shift", 1)
        if root < 2 or budget == 0:
            return root
        key = "up", root, budget
        if key not in self.memo:
            i, a, b = self.nodes[root]
            low, high = self.up(a, budget), self.up(b, budget)
            if budget >= self.cost[i]:
                high = self.apply("or", high, self.up(a, budget-self.cost[i]))
            self.save(key, self.node(i, low, high))
        return self.memo[key]

    def cube(self, values):
        self.work.charge("cube", len(values))
        root = 1
        for i, bit in sorted(values.items(), reverse=True):
            root = self.node(i, 0, root) if bit else self.node(i, root, 0)
        return root

    def match(self, root, active):
        while root >= 2:
            self.work.charge("lookup", 1)
            i, low, high = self.nodes[root]
            root = high if self.ids[i] in active else low
        return bool(root)

    def exclusions(self):
        """Widen paths through the difference and verify equality modulo static clauses."""
        good = self.layers[-1]
        bad = self.apply("diff", self.legal, good)
        remaining = self.legal
        while bad:
            values = {}
            root = bad
            while root >= 2:
                i, low, high = self.nodes[root]
                values[i] = not low
                root = low or high
            for i in list(values):
                bit = values.pop(i)
                if self.apply("and", self.cube(values), good):
                    values[i] = bit
            self.work.charge("exclusion", len(values)+1, 2000000)
            cube = self.cube(values)
            bad = self.apply("diff", bad, cube)
            remaining = self.apply("diff", remaining, cube)
            yield tuple(-self.ids[j] if v else self.ids[j] for j, v in sorted(values.items()))
        require(remaining == good)

    def predecessor(self, root, target):
        """Return a minimum deletion set into the preceding reach layer."""
        @cache
        def best(node):
            self.work.charge("previous", 1)
            if node < 2:
                return (0, 0) if node else None
            j, a, b = self.nodes[node]
            if self.ids[j] not in target:
                return best(a)
            if self.cost[j] > self.cap:
                return best(b)
            low, high = best(a), best(b)
            if low is None:
                return high
            low = low[0]+self.cost[j], low[1] | (1 << j)
            return min(low, high) if high is not None else low

        result = best(root)
        best.cache_clear()
        require(result is not None and 0 < result[0] <= self.cap)
        return {v for j, v in enumerate(self.ids) if result[1] >> j & 1}

    def trace(self, target):
        current = set(target).intersection(self.ids)
        last = next(j for j, root in enumerate(self.layers) if self.match(root, current))
        result = []
        for j in range(last-1, -1, -1):
            step = self.predecessor(self.layers[j], current)
            require(step and step <= current)
            result.append(step)
            current -= step
            require(self.match(self.layers[j], current))
        return result[::-1]


class SymbolicRoute(Route):
    @staticmethod
    def exclusions(bits, local, weights, cap, work):
        yield from Image(bits, local, weights, cap, work).exclusions()

    def leg(self, block, local, target, work):
        if local is None or not block & target:
            return super().leg(block, local, target, work)
        return Image(sorted(block), local, self.weights, self.cap, work).trace(target)
