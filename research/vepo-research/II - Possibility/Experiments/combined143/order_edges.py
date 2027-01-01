"""Compile legality on both sides of a fixed file change in one traversal."""

from migration_check import require
from products import bits


class Edges:
    def __init__(self, scheduler, pivot, work):
        s = scheduler
        if len(s.paths) > 256 or s.varying > 65_536:
            raise OverflowError("pivot problem too large")
        require(type(pivot) is int and pivot > 0 and pivot.bit_count() == 1
                and pivot & s.universe)
        self.work = work
        self.pivot = pivot
        self.null = sum(i for i in bits(s.universe ^ pivot)
                        if s.cost(i) == s.cost(s.universe ^ i) == 0)
        active = s.universe ^ pivot ^ self.null
        # Each reward slot can apply before the pivot, after it, or both.
        # A null digit occurs only in pairs A = B = {digit}. Fix it low.
        self.base = [s.varying, s.varying]
        terms = []
        weights = {i: 0 for i in bits(active)}
        for value, bag in enumerate((s.start, s.finish)):
            for mask, count in bag.items():
                if value and mask & self.null:
                    continue
                sides = (value,) if mask & pivot else (0, 1)
                rest = mask & active
                if not rest:
                    for side in sides:
                        self.base[side] -= count
                    continue
                work.charge("incidences", rest.bit_count())
                for i in bits(rest):
                    weights[i] += count
                terms.append((rest, value, sides, count))
        self.order = sorted(weights, key=lambda i: (-weights[i], i))
        rank = {i: k for k, i in enumerate(self.order)}
        self.fail = [[0, 0] for _ in self.order]
        self.end = [0]*len(self.order)
        self.side = [0, 0]
        n = 0
        for rest, value, sides, count in terms:
            block = ((1 << count)-1) << n
            n += count
            last = 0
            for i in bits(rest):
                k = rank[i]
                self.fail[k][1-value] |= block
                last = max(k, last)
            self.end[last] |= block
            for side in sides:
                self.side[side] |= block
        self.initial = (1 << n)-1

    def solve(self, peak, emit=False):
        """Count edges or list their predecessor masks, excluding nulls."""
        self.work.charge("thresholds", 1, 20)
        memo = {}
        left, right = self.side

        def child(k, alive, a, b, value):
            alive &= ~self.fail[k][value]
            earned = alive & self.end[k]
            return (k+1, alive ^ earned, max(0, a-(earned & left).bit_count()),
                    max(0, b-(earned & right).bit_count()))

        def count(k, alive, a, b):
            if not (a or b):
                return 1 << (len(self.order)-k)
            if a > (alive & left).bit_count() or b > (alive & right).bit_count():
                return 0
            key = k, alive, a, b
            if key not in memo:
                self.work.charge("keys", 1, 250_000)
                self.work.charge("payload", (alive.bit_length()+7)//8, 64_000_000)
                memo[key] = count(*child(*key, 0)) + count(*child(*key, 1))
            return memo[key]

        def walk(state, mask):
            k = state[0]
            if k == len(self.order):
                yield mask
                return
            for value in (0, 1):
                sub = child(*state, value)
                if count(*sub):
                    yield from walk(sub, mask | value*self.order[k])

        root = (0, self.initial, *(max(0, v-peak) for v in self.base))
        try:
            size = count(*root)
            if not emit:
                return size
            self.work.charge("edges", size, 4096)
            out = list(walk(root, 0)) if size else []
            require(len(out) == size)
            return out
        finally:
            memo.clear()

    def minimum(self, upper):
        lo, hi = -1, upper
        for step in range(19):
            if hi == lo+1:
                return hi
            mid = hi-1 if step < 2 else (lo+hi)//2
            if self.solve(mid):
                hi = mid
            else:
                lo = mid
        if hi != lo+1:
            raise OverflowError("pivot bisection limit")
        return hi
