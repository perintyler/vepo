"""Index distinct visible repairs by minimum distance between physical realizations."""

from collections import Counter
import resource
import sys

from attached_rules import TRUE
from effect_compile import encode
from migration_check import require
from nearest_reduce import Infeasible, elimination_order, reduce_formula
from order_blocks import Work
from repair_rules import holds
from response_diagram import Responses
from spectrum_circuit import Circuit, UNIT


class Budget(Work):
    """Cumulative operation limits plus a periodic process high-water guard."""

    def charge(self, key, n, limit=40000000):
        if key in ("nodes", "memo", "gates", "proof", "live") and not self[key] % 128:
            size = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if sys.platform != "darwin":
                size *= 1024
            if size > 360*1024**2:
                raise OverflowError("spectrum process memory")
        super().charge(key, n, limit)


def formula(model, base, final, callers, chunks, work):
    """Demand equality for every occurrence flag, including gratuitous changes."""
    require(all(type(i) is int and i > 0 and type(b) is bool for i, b in model.items()))
    require(3*max(model, default=0)+len(chunks) < TRUE)
    for group in (base, final, callers.values(), (q for _, q, _ in chunks)):
        for row in group:
            work.charge("validation", 1+len(row), 2000000)
            require(all(type(t) is int and (abs(t) in model or abs(t) == TRUE) for t in row))
    rows, payments, flags, _ = encode(model, base, final, callers, chunks, work)
    extra = set()
    for flag, j in flags.items():
        terms = {-abs(t) if holds(model, t) else abs(t) for t in chunks[j][1] if t != TRUE}
        if max(terms) < 0:
            extra.add(frozenset({-flag} | {-t for t in terms}))
        else:
            extra.update(frozenset((-flag, t)) for t in terms)
    work.charge("reverse", sum(map(len, extra)), 2000000)
    return rows | extra, payments, flags


class Histograms:
    """A message maps normalized responses to disjoint families of visible choices."""

    def __init__(self, seq, circuit, work):
        self.dd = Responses(seq, work)
        self.work = work
        self.circuit = circuit
        self.buckets = [[] for _ in range(len(seq)+1)]

    def put(self, histogram, after=-1):
        self.work.charge("factors", 1, 2000000)
        if not histogram:
            raise Infeasible("empty response")
        level = min(self.dd.level[n] for n in histogram)
        require(level > after)
        self.buckets[level].append(histogram)

    def add(self, table, edge, family):
        node, shift = edge
        if node:
            self.work.charge("arrivals", 1, 2000000)
            moved = family.moved(shift)
            table[node] = self.circuit.plus(table[node], moved) if node in table else moved
            self.work["keys"] = max(self.work["keys"], len(table))

    def join(self, left, right):
        table = {}
        for i, x in left.items():
            self.work.charge("products", len(right), 2000000)
            for j, y in right.items():
                edge = self.dd.minimum([([(i, 0), (j, 0)], 0)])
                if edge[0]:
                    self.add(table, edge, self.circuit.times(x, y))
        if not table:
            raise Infeasible("empty join")
        return table

    def project(self, level, i, visible, cost):
        parts = self.buckets[level]
        self.buckets[level] = []
        if not parts:
            parts = [{1: UNIT}]
        while len(parts) > 1:
            self.work.charge("sort", len(parts))
            parts.sort(key=len, reverse=True)
            parts.append(self.join(parts.pop(), parts.pop()))
        table = {}
        for n, family in parts[0].items():
            low, high = self.dd.split(n, level)
            if visible:
                for sign, (node, fee) in ((-i, low), (i, high)):
                    if node:
                        labelled = self.circuit.label(family, sign)
                        self.add(table, (node, fee+cost[sign]), labelled)
            else:
                # A hidden tie witnesses a single output. Decide before combining histories.
                edge = self.dd.minimum([([low], cost[-i]), ([high], cost[i])])
                self.add(table, edge, family)
        self.put(table, level)

    def compile(self, seq, rows, visible, cost, base):
        self.put({1: UNIT.moved(base)})
        for row in sorted(map(sorted, rows)):
            node, fee = self.dd.clause(row)
            if not node:
                raise Infeasible("empty clause")
            self.put({node: UNIT.moved(fee)})
        for level, i in enumerate(seq):
            self.project(level, i, i in visible, cost)
        root = UNIT
        for table in self.buckets[-1]:
            require(table.keys() == {1})
            root = self.circuit.times(root, table[1])
        return root


class EffectSpectrum:
    """Exact distance counts with reversible addresses for changed occurrence sets."""

    def __init__(self, model, base, final, callers, chunks, delay=2):
        require(type(delay) is int and 0 <= delay <= 16000)
        self.work = Budget()
        self.counts = {}
        rows, payments, flags = formula(model, base, final, callers, chunks, self.work)
        try:
            simple, visible, fixed, expand = reduce_formula(rows, set(flags), self.work)
            self.visible = visible
            self.on = {j for i, j in flags.items() if i in fixed}
            self.signs = {j: expand[i] for i, j in flags.items() if i in expand}
            cost = Counter(expand[i] for i in payments if i in expand)
            seq = elimination_order(simple, visible, expand, self.work, delay)
            self.circuit = Circuit(self.work)
            builder = Histograms(seq, self.circuit, self.work)
            root = builder.compile(seq, simple, visible, cost, len(payments & fixed))
            del builder
            self.counts = self.circuit.finish(root)
        except Infeasible:
            self.circuit = None

    def _expand(self, signs):
        require(len(signs) == len(self.visible) and set(map(abs, signs)) == self.visible)
        return frozenset(self.on | {j for j, s in self.signs.items() if s in signs})

    def select(self, distance, rank, work):
        if type(distance) is not int or type(rank) is not int or not 0 <= rank < self.counts.get(distance, 0):
            raise ValueError("invalid distance or rank")
        return self._expand(self.circuit.select(distance, rank, work))

    def address(self, changes, work):
        changes = frozenset(changes)
        if not self.counts or any(type(j) is not int for j in changes):
            raise ValueError("invalid output")
        signs = {s if j in changes else -s for j, s in self.signs.items()}
        require(self._expand(signs) == changes)
        return self.circuit.address(signs, work)
