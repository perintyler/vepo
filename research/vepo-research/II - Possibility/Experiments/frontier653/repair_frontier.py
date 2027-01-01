"""Count and select all nondominated caller-preserving edit masks."""

from collections import defaultdict

from migration_check import require
from order_blocks import Work
from price_pruning import TRUE
from repair_cover import leq
from repair_index import build, can_skip_prices
from repair_rules import holds, valid


class Choices:
    def __init__(self, count=0):
        self.count = count
        self._arcs = []

    def add(self, previous, mask):
        self._arcs.append((previous, mask))
        self.count += previous.count

    def select(self, rank):
        """Retrieve one distinct mask by zero-based rank in construction order."""
        if type(rank) is not int or not 0 <= rank < self.count:
            raise IndexError(rank)
        result = set()
        node = self
        while node._arcs:
            for previous, mask in node._arcs:
                if rank < previous.count:
                    result.update(mask)
                    node = previous
                    break
                rank -= previous.count
            else:
                raise ValueError("inconsistent rank index")
        return frozenset(result)


def options(index, x, work, priced):
    def active(r):
        return all(holds(x, t) for t in r)

    bad = tuple(g for g in index.guards if not valid(x, [g]))
    for mask, reject, items in index.table[bad]:
        work.charge("test", len(reject)+1)
        if any(active(r) for r in reject):
            continue
        if not priced:
            yield mask, frozenset(), 0
            continue
        work.charge("terms", len(items))
        delta = [(p, n) for p, r, n in items if active(r)]
        yield mask, frozenset(p for p, _ in delta), sum(n for _, n in delta)


class Frontier:
    def __init__(self, rows, guards, callers, chunks):
        rows = list(map(tuple, rows))
        guards = list(map(tuple, guards))
        callers = {j: tuple(r) for j, r in callers.items()}
        chunks = [(p, tuple(r), n) for p, r, n in chunks]
        self.work = Work()
        for r in [*rows, *guards, *callers.values(), *(r for _, r, _ in chunks)]:
            self.work.charge("input", 1+len(r), 2000000)
            require(all(type(t) is int and 0 < abs(t) <= TRUE for t in r))
        require(all(type(n) is int and n >= 0 for _, _, n in chunks))
        self._indices = build(rows, guards, callers, chunks, self.work)
        indices = self._indices or []
        self.components = len(indices)
        self.last = {p: j for j, ix in enumerate(indices) for p in ix.paths}
        feasibility = frozenset(i for ix in indices for i in ix.feasible_bits)
        self.support = feasibility.union(i for ix in indices for i in ix.price_bits)
        self.mask_support = feasibility if can_skip_prices(indices) else self.support

    def _read(self, x, work, priced):
        """Promise x is the restriction of a valid old model to the required bits."""
        bits = self.support if priced else self.mask_support
        if not all(i in x and type(x[i]) is bool for i in bits):
            raise ValueError("missing or invalid input bit")
        if self._indices is None:
            return {}
        live = {frozenset(): {(0, 0, 0): Choices(1)}}
        for j, index in enumerate(self._indices):
            choices = list(options(index, x, work, priced))
            following = defaultdict(dict)
            for paid, store in live.items():
                for mask, paths, size in choices:
                    active = paths | paid
                    boundary = frozenset(p for p in active if self.last[p] > j)
                    closed = len(active)-len(boundary)
                    for (a, b, c), node in store.items():
                        work.charge("arcs", 1, 400000)
                        work.charge("cells", 1+len(boundary)+len(mask), 2000000)
                        key = (a+len(mask), b+closed, c+size) if priced else (0, 0, 0)
                        group = following[boundary]
                        if key not in group:
                            work.charge("nodes", 1, 150000)
                            group[key] = Choices()
                        group[key].add(node, mask)
            live = {}
            for paid, store in following.items():
                work.charge("filter", len(store)**2)
                live[paid] = {k: node for k, node in store.items()
                              if not any(t != k and leq(t, k) for t in store)}
            if not live:
                return {}
        return live[frozenset()]

    def prices(self, x, work=None):
        """Return a mapping from cost triples to counted choices."""
        return self._read(x, Work() if work is None else work, True)

    def masks(self, x, work=None):
        """Return counted choices across the whole frontier, omitting prices."""
        result = Choices()
        priced = self.mask_support == self.support
        for node in self._read(x, Work() if work is None else work, priced).values():
            result.add(node, frozenset())
        return result
