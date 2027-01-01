"""All inclusion-minimal scheduling refinements for robust approval group budgets."""
from functools import lru_cache
from typing import NamedTuple

from channels import Channels
from flexible import extend, requirements
from grouping import possible
from progress import _bits



class State(NamedTuple):
    order: tuple
    price: int
    extra: tuple
    merges: tuple

    def dominates(self, other):
        return self.price <= other.price and all(not bits & ~other.order[i]
                                                 for i, bits in self.extra)

    def added(self):
        return sum(bits.bit_count() for i, bits in self.extra)


def components(down, teams, trace):
    for channel, tests in Channels(down, teams, trace).tests.items():
        rows = tuple(dict.fromkeys((t.direct, t.need) for t in tests))
        edges = [0]*len(rows)
        for i, row in enumerate(rows):
            for j in range(i):
                if possible(down, (row, rows[j])):
                    edges[i] |= 1 << j
                    edges[j] |= 1 << i
        remaining = (1 << len(rows))-1
        while remaining:
            group = front = remaining & -remaining
            while front:
                reach = 0
                for i in _bits(front):
                    reach |= edges[i]
                front = reach & ~group
                group |= front
            remaining ^= group
            yield channel, rows, tuple(edges), group


class Frontier:
    def __init__(self, down, teams, trace, budget, limit=100000):
        self.calls = self.peak = 0
        self.limit = limit
        self.base = tuple(down)
        self.minimum = lru_cache(100000)(self._minimum)
        self.deadlines = {}
        initial = 0
        parts = []
        for channel, rows, edges, group in components(down, teams, trace):
            if group.bit_count() == 1:
                initial += 1
            else:
                count = self.minimum(edges, group)
                parts.append((count, channel, rows, edges, group))
        self.lower = initial+sum(p[0] for p in parts)
        frontier = [State(self.base, initial, (), ())] if budget >= self.lower else []
        spare = budget-self.lower
        for least, ch, rows, edges, group in sorted(parts, key=lambda p: -p[0]):
            spare += least
            output = []
            for s in frontier:
                self.assign(s, ch, rows, edges, group, spare+initial-s.price, (), output)
            initial += least
            spare -= least
            frontier = output
            self.peak = max(self.peak, len(frontier))
        self.states = frontier
        self.minimum.cache_clear()

    def charge(self):
        self.calls += 1
        if self.calls > self.limit:
            raise OverflowError("partition and closure budget")

    def choices(self, edges, group):
        p = min(_bits(group), key=lambda i: (edges[i] & group).bit_count())

        def generate(current, available):
            self.charge()
            for i in _bits(available):
                available ^= 1 << i
                yield from generate(current | (1 << i), available & edges[i])
            yield current
        yield from generate(1 << p, edges[p] & group)

    def _minimum(self, edges, group):
        if not group:
            return 0
        return 1+min(self.minimum(edges, group ^ g) for g in self.choices(edges, group))

    def assign(self, s, ch, rows, edges, group, cap, chosen, out):
        if self.minimum(edges, group) > cap:
            return
        if group:
            for g in self.choices(edges, group):
                self.assign(s, ch, rows, edges, group ^ g, cap-1, chosen+(g,), out)
            return
        merges = tuple((ch, tuple(rows[i] for i in _bits(g)))
                       for g in chosen if g.bit_count() > 1)
        rules = requirements([rows for channel, rows in merges])
        for _, d in rules:
            if d not in self.deadlines:
                maximal = d
                for v in _bits(d):
                    maximal &= ~(self.base[v] ^ (1 << v))
                self.deadlines[d] = tuple(_bits(maximal))
        self.witness(s.order, s.price+len(chosen), s.merges+merges, rules, out)

    def witness(self, order, price, merges, rules, out):
        self.charge()
        candidate = State(order, price, tuple((i, v ^ self.base[i]) for i, v in enumerate(order)
                                              if v != self.base[i]), merges)
        if any(t.dominates(candidate) for t in out):
            return
        choice = None
        for i, d in rules:
            if any(order[j] >> i & 1 for j in self.deadlines[d]):
                continue
            opts = [(i, j) for j in self.deadlines[d] if not order[i] >> j & 1]
            if not opts:
                return
            if choice is None or len(opts) < len(choice):
                choice = opts
        if choice is None:
            out[:] = [t for t in out if not candidate.dominates(t)]
            out.append(candidate)
        else:
            for i, j in choice:
                self.witness(extend(order, i, j), price, merges, rules, out)
