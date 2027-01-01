"""Exact score-loss distributions on implication-closed edit masks.

A positive preference rewards selecting an edit by one, a negative one
penalizes it by one. Variables are numbered 1..n. Bit i-1 represents i.
"""

from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    nodes: int = 120_000
    calls: int = 2_000_000
    cached: int = 100_000
    transitions: int = 2_000_000
    live: int = 100_000

    def __post_init__(self):
        if any(type(x) is not int or x < 1 for x in vars(self).values()):
            raise ValueError("expected positive integer budgets")


def _members(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def _shift(ref, amount):
    return ref[0] + amount, ref[1]


class _Scores:
    """An integer plus an ordered diagram. The low edge always costs zero."""

    def __init__(self, n, limits):
        self.n = n
        self.limits = limits
        self.nodes = [(n, 0, 0, 0)]
        self.bounds = [(0, 0)]
        self.intern = {}
        self.cache = {}
        self.calls = self.transitions = self.peak = 0

    def tick(self):
        if self.calls >= self.limits.calls:
            raise OverflowError("construction call limit")
        self.calls += 1

    def remember(self, key, value):
        if len(self.cache) >= self.limits.cached:
            self.cache.clear()
        self.cache[key] = value
        return value

    def node(self, level, left, right):
        if left == right:
            return left
        a, i = left
        b, j = right
        key = level, i, j, b - a
        if key not in self.intern:
            if len(self.nodes) >= self.limits.nodes:
                raise OverflowError("diagram node limit")
            self.intern[key] = len(self.nodes)
            self.nodes.append(key)
            self.bounds.append((
                min(self.bounds[i][0], self.bounds[j][0] + b - a),
                max(self.bounds[i][1], self.bounds[j][1] + b - a),
            ))
        return a, self.intern[key]

    def fork(self, level, v):
        k, i, j, delta = self.nodes[v]
        if level == k:
            return (0, i), (delta, j)
        return (0, v), (0, v)

    def combine(self, maximum, left, right):
        self.tick()
        a, i = left
        b, j = right
        if maximum:
            if i == j:
                return max(a, b), i
            if a + self.bounds[i][0] >= b + self.bounds[j][1]:
                return left
            if b + self.bounds[j][0] >= a + self.bounds[i][1]:
                return right
            offset, relative = a, b - a
        else:
            if not i or not j:
                return a + b, i or j
            offset, relative = a + b, 0
        key = maximum, i, j, relative
        if key not in self.cache:
            level = min(self.nodes[i][0], self.nodes[j][0])
            p, q = self.fork(level, i)
            x, y = self.fork(level, j)
            low = self.combine(maximum, p, _shift(x, relative))
            high = self.combine(maximum, q, _shift(y, relative))
            self.remember(key, self.node(level, low, high))
        return _shift(self.cache[key], offset)

    def pin(self, root, positive, negative):
        """Override signs. Charge two on negative inputs forced positive."""
        def visit(v, start):
            self.tick()
            k = self.nodes[v][0]
            # An overridden positive needs its correction even if the
            # original residual function skipped that sign entirely.
            remaining = positive >> start
            if remaining:
                k = min(k, start + (remaining & -remaining).bit_length() - 1)
            if k == self.n:
                return 0, 0
            if not (positive | negative) >> k:
                return 0, v
            key = "pin", v, positive >> k, negative >> k, k
            if key in self.cache:
                return self.cache[key]
            (a, i), (b, j) = self.fork(k, v)
            if positive >> k & 1:
                high = _shift(visit(j, k + 1), b)
                value = self.node(k, _shift(high, -2), high)
            elif negative >> k & 1:
                value = _shift(visit(i, k + 1), a)
            else:
                low = _shift(visit(i, k + 1), a)
                high = _shift(visit(j, k + 1), b)
                value = self.node(k, low, high)
            return self.remember(key, value)

        return _shift(visit(root[1], 0), root[0])

    def histogram(self, old, new):
        layers = [Counter() for _ in range(self.n)]
        result = Counter()
        live = 0

        def push(i, j, delta, start, count):
            nonlocal live
            if i == j:
                result[delta] += count << (self.n - start)
                return
            level = min(self.nodes[i][0], self.nodes[j][0])
            key = i, j, delta
            layer = layers[level]
            if key not in layer:
                if live >= self.limits.live:
                    raise OverflowError("histogram storage limit")
                live += 1
                self.peak = max(self.peak, live)
            layer[key] += count << (level - start)

        push(old[1], new[1], old[0] - new[0], 0, 1)
        for k, layer in enumerate(layers):
            while layer:
                (i, j, delta), count = layer.popitem()
                live -= 1
                for (a, x), (b, y) in zip(self.fork(k, i), self.fork(k, j)):
                    if self.transitions >= self.limits.transitions:
                        raise OverflowError("histogram transition limit")
                    self.transitions += 1
                    push(x, y, delta + a - b, k + 1, count)
        if min(result) < 0 or sum(result.values()) != 1 << self.n:
            raise ArithmeticError("loss accounting failure")
        return dict(sorted(result.items()))


class Preferences:
    """Compile implications (-i, j) once and query many new constraints.

    All signs are independent and equiprobable in loss(). For a single
    preference, score() and least() take a bit mask of positive signs.
    Calls on one object are sequential. Statistics describe the last query.
    """

    def __init__(self, n, rules, order=None, *, limits=Limits()):
        if type(n) is not int or not 1 <= n <= 96:
            raise ValueError("expected 1..96 variables")
        self.n = n
        self.order = tuple(range(1, n + 1) if order is None else order)
        if (any(type(v) is not int for v in self.order)
                or sorted(self.order) != list(range(1, n + 1))):
            raise ValueError("expected a permutation of 1..n")
        self._level = {v: k for k, v in enumerate(self.order)}
        self._up = [1 << k for k in range(n)]
        for count, (a, b) in enumerate(rules, 1):
            if count > 10_000:
                raise OverflowError("implication limit")
            if type(a) is not int or type(b) is not int or not -n <= a < 0 < b <= n:
                raise ValueError("expected implication (-i, j)")
            self._up[self._level[-a]] |= 1 << self._level[b]
        for k in range(n):
            for i in range(n):
                if self._up[i] >> k & 1:
                    self._up[i] |= self._up[k]
        self._down = [0] * n
        for i, row in enumerate(self._up):
            for j in _members(row):
                self._down[j] |= 1 << i

        self._m = _Scores(n, limits)
        self._root = self._compile()
        self._m.cache.clear()
        self.base_nodes = len(self._m.nodes)
        self.base_calls = self._m.calls
        self.last_work = {}

    def _compile(self):
        m = self._m
        related = [a | b for a, b in zip(self._up, self._down)]
        solved = {0: (0, 0)}

        def solve(bits):
            m.tick()
            if bits in solved:
                return solved[bits]
            if len(solved) >= m.limits.cached:
                raise OverflowError("residual graph limit")
            # Within a residual set the original transitive closure
            # still records every implication, including indirect ones.
            component = 0
            pending = bits & -bits
            while pending:
                i = (pending & -pending).bit_length() - 1
                component |= 1 << i
                pending = (pending | related[i]) & bits & ~component
            if component != bits:
                result = m.combine(False, solve(component), solve(bits ^ component))
            else:
                pivot = max(_members(bits), key=lambda i: (related[i] & bits).bit_count())
                on = self._up[pivot] & bits
                off = self._down[pivot] & bits
                weights = (0, 0)
                for k in reversed(list(_members(on))):
                    weights = m.node(k, _shift(weights, -1), _shift(weights, 1))
                take = m.combine(False, weights, solve(bits ^ on))
                result = m.combine(True, take, solve(bits ^ off))
            if len(solved) >= m.limits.cached:
                raise OverflowError("residual graph limit")
            solved[bits] = result
            return result

        return solve((1 << self.n) - 1)

    def score(self, positive):
        """Maximum total gain for a mask of positive signs."""
        if type(positive) is not int or not 0 <= positive < 1 << self.n:
            raise ValueError("invalid positive mask")
        value, v = self._root
        while v:
            k, i, j, d = self._m.nodes[v]
            if positive >> (self.order[k] - 1) & 1:
                v = j
                value += d
            else:
                v = i
        return value

    def least(self, positive):
        """Numerically smallest mask attaining score(positive)."""
        best = self.score(positive)
        chosen = 0
        for i in _members(positive):
            if self.score(positive ^ (1 << i)) < best:
                chosen |= self._up[self._level[i + 1]]
        return sum(1 << (self.order[k] - 1) for k in _members(chosen))

    def _pins(self, cube):
        on = off = 0
        for count, literal in enumerate(cube, 1):
            if count > 2 * self.n:
                raise OverflowError("literal limit")
            if type(literal) is not int or not 1 <= abs(literal) <= self.n:
                raise ValueError("invalid signed literal")
            k = self._level[abs(literal)]
            if literal > 0:
                on |= self._up[k]
            else:
                off |= self._down[k]
        return on, off

    def loss(self, cubes):
        """Count sign vectors by score loss. None means no feasible mask.

        Pass a disjunction of conjunctions of signed literals. For example,
        [(-1,), (2,)] adds 1 implies 2. [(1, -2)] requires 1 and forbids 2.
        An empty list forbids every mask. An empty conjunction accepts all.
        """
        m = self._m
        m.transitions = m.peak = m.calls = 0
        try:
            result = None
            for index, cube in enumerate(cubes, 1):
                if index > 256:
                    raise OverflowError("cube limit")
                on, off = self._pins(cube)
                if on & off:
                    continue
                part = m.pin(self._root, on, off)
                result = part if result is None else m.combine(True, result, part)
            return None if result is None else m.histogram(self._root, result)
        finally:
            self.last_work = dict(nodes=len(m.nodes) - self.base_nodes, calls=m.calls,
                                  transitions=m.transitions, peak=m.peak)
            # A failed or successful query leaves the original compiler intact.
            m.cache.clear()
            while len(m.nodes) > self.base_nodes:
                del m.intern[m.nodes.pop()]
                m.bounds.pop()
