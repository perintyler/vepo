"""Saturate monotone weighted moves without storing intermediate reach layers."""

from functools import cache

from migration_check import require
from route_components import Route, lifetime
from route_image import Image


def minimum_total_bound(start, end, hard, peak, work):
    """At Hamming equality every unchanged coordinate stays fixed."""
    groups, _, _ = lifetime(start, end, hard, work)
    return max(peak, max(map(len, groups.values()), default=0))


def layout(bits, local, work):
    """Remove a balanced pivot, then process smaller components first."""
    graph = {i: set() for i in bits}
    for retiring, arriving, _ in local:
        scope = retiring | arriving
        work.charge("layout", len(scope)**2)
        for i in scope:
            graph[i].update(scope-{i})

    def split(active):
        result = []
        while active:
            first = active.pop()
            todo = [first]
            for i in todo:
                work.charge("separator", len(graph[i])+1)
                extra = graph[i] & active
                todo.extend(extra)
                active -= extra
            result.append(set(todo))
        return result

    def walk(block):
        if len(block) <= 1:
            return sorted(block)

        def score(i):
            return max(map(len, split(block-{i}))), -len(graph[i] & block), i

        pivot = min(block, key=score)
        parts = sorted(split(block-{pivot}), key=lambda c: (len(c), min(c)))
        return [pivot] + [i for part in parts for i in walk(part)]

    return walk(set(bits))


class Saturation(Image):
    """One reachable root for every exterior assignment."""

    def __init__(self, bits, local, weights, cap, work):
        context = sorted(set().union(*(t for _, _, t in local)))
        if len(bits)+len(context) > 256 or cap > 64:
            raise OverflowError("image scope")
        self.work, self.cap = work, cap
        self.ids = layout(bits, local, work)+context
        self.pos = {i: j for j, i in enumerate(self.ids)}
        self.cost = [weights[i] for i in self.ids[:len(bits)]]+[cap+1]*len(context)
        require(all(0 < weights[i] <= cap for i in bits))
        size = len(self.ids)
        self.nodes = [(size, 0, 0), (size, 1, 1)]
        self.pool = {}
        self.memo = {}
        self.legal = self.static(local)
        empty = self.cube({j: False for j in range(len(bits))})
        require(self.apply("and", empty, self.legal) == empty)
        self.layers = [self.close(self.legal, self.apply("diff", self.legal, empty))]

    def static(self, local):
        """A bit per unsatisfied row. Reject at its final variable."""
        width = (len(local)+63)//64
        self.work.charge("maskwords", 3*width*len(self.ids), 2000000)
        masks = [[0, 0, 0] for _ in self.ids]
        for j, (negative, positive, context) in enumerate(local):
            for i in negative:
                masks[self.pos[i]][0] |= 1 << j
            for i in positive | context:
                masks[self.pos[i]][1] |= 1 << j
            last = max(self.pos[i] for i in negative | positive | context)
            masks[last][2] |= 1 << j

        def build(i, live):
            if not live:
                return 1
            key = "build", i, live
            if key not in self.memo:
                self.work.charge("maskwords", width, 2000000)
                a, b, last = masks[i]
                lo, hi = live & ~a, live & ~b
                low = 0 if lo & last else build(i+1, lo)
                high = 0 if hi & last else build(i+1, hi)
                self.save(key, self.node(i, low, high))
            return self.memo[key]

        return build(0, (1 << len(local))-1)

    def split(self, x, y):
        i, a, b = self.nodes[x]
        j, c, d = self.nodes[y]
        if i > j:
            a = b = x
        if j > i:
            c = d = y
        return min(i, j), a, b, c, d

    def remove(self, x, y, budget):
        """Subtract the upward image of y, allowing zero additional flips."""
        self.work.charge("remove", 1)
        if not x or x == y or y == 1:
            return 0
        if not y:
            return x
        if not budget:
            return self.apply("diff", x, y)
        key = "rm", x, y, budget
        if key not in self.memo:
            i, a, b, c, d = self.split(x, y)
            low = self.remove(a, c, budget)
            high = self.remove(b, d, budget)
            if self.cost[i] <= budget:
                high = self.remove(high, c, budget-self.cost[i])
            self.save(key, self.node(i, low, high))
        return self.memo[key]

    def close(self, legal, unseeded):
        """A move may cross low to high exactly once and can never return."""
        self.work.charge("close", 1)
        if legal == unseeded:
            return 0
        if not unseeded:
            return legal
        key = "reach", legal, unseeded
        if key not in self.memo:
            i, a, b, c, d = self.split(legal, unseeded)
            low = self.close(a, c)
            if self.cost[i] <= self.cap:
                d = self.remove(d, low, self.cap-self.cost[i])
            high = self.close(b, d)
            self.save(key, self.node(i, low, high))
        return self.memo[key]

    def predecessor(self, root, target):
        """Delete at least one moving bit, including levels skipped in the BDD."""
        @cache
        def visit(v, j, strict):
            self.work.charge("previous", 1)
            if visit.cache_info().misses > 100000:
                raise OverflowError("trace memo")
            if not v:
                return None
            if j == len(self.ids):
                require(v == 1)
                return None if strict else (0, 0)
            i, a, b = self.nodes[v]
            if i > j:
                a = b = v
            if self.ids[j] not in target:
                return visit(a, j+1, strict)
            high = visit(b, j+1, strict)
            if self.cost[j] > self.cap:
                return high
            low = visit(a, j+1, False)
            if low is None:
                return high
            low = low[0]+self.cost[j], low[1] | (1 << j)
            return low if high is None else min(low, high)

        result = visit(root, 0, True)
        visit.cache_clear()
        require(result is not None and 0 < result[0] <= self.cap)
        return {v for j, v in enumerate(self.ids) if result[1] >> j & 1}

    def trace(self, target):
        root = self.layers[-1]
        current = set(self.ids) & target
        moving = {v for v, cost in zip(self.ids, self.cost) if cost <= self.cap}
        steps = []
        require(self.match(root, current))
        while current & moving:
            step = self.predecessor(root, current)
            require(step and step <= current & moving)
            current -= step
            steps.append(step)
            require(self.match(root, current))
        return steps[::-1]


class SaturatedRoute(Route):
    @staticmethod
    def exclusions(bits, local, weights, cap, work):
        yield from Saturation(bits, local, weights, cap, work).exclusions()

    def leg(self, block, local, target, work):
        if local is None or not block & target:
            return super().leg(block, local, target, work)
        return Saturation(sorted(block), local, self.weights, self.cap, work).trace(target)
