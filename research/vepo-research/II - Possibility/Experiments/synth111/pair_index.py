"""Synthesize one representative per main trace and a two-address router."""

from dataclasses import dataclass
from functools import cache

from guarded_reach import Diagram, digit, labels, union
from products import bits
from trace_index import LabelIndex, revealed, value


@dataclass(frozen=True)
class Plan:
    switch: int
    shared: int
    donor: int
    individual: tuple

    def report(self):
        return dict(switch=self.switch.bit_length() or None,
                    shared=labels(self.shared), donor=self.donor.bit_length() or None,
                    individual=[(b.bit_length(), r.bit_length()) for b, r in self.individual])

    def fill(self, label):
        y = sum(b for b, r in self.individual if label & r)
        if label & self.donor and (not self.switch or label & self.switch):
            y |= self.shared
        return y

    def adjust(self, x):
        y = x | self.switch
        if self.switch and not x & self.switch:
            y |= self.donor
        else:
            y ^= self.donor
        for b, r in self.individual:
            if bool(x & b) != bool(x & r):
                y ^= r
        return y


def hidden(d, graph, masks, exceptions, primary):
    """Always read by main, invisible from every possibly exceptional root."""
    seen = {i for i, row in enumerate(exceptions) if row}
    todo = list(seen)
    while todo:
        arcs = graph[todo.pop()]
        d.charge(len(arcs))
        for j, _ in arcs:
            if j not in seen:
                seen.add(j)
                todo.append(j)
    always = sum(digit(i) for i, v in enumerate(primary, 1) if v == 1)
    return always & ~union(masks[i] for i in seen)


def candidate(d, primary, exceptions, available, switch, stats):
    """Try no switch or one hidden digit forced to one."""
    @cache
    def restrict(v):
        if not d.supports[v] & switch:
            return v
        j, low, high = d.nodes[v]
        if digit(j) == switch:
            return high
        return d.make(j, restrict(low), restrict(high))

    fixed = [restrict(v) for v in primary]
    if any(d.apply(a, b) != a for a, b in zip(primary, fixed, strict=True)):
        return None
    free = available & ~switch & ~union(d.supports[v] for v in fixed)
    outputs = personal = 0
    for row in exceptions:
        for b, v in row.items():
            residual = restrict(v)
            if not residual:
                continue
            assert d.apply(v, residual) == residual
            outputs |= b
            if b & personal:
                continue
            for j, other in row.items():
                if j == b:
                    continue
                stats["pair_tests"] += 1
                if stats["pair_tests"] > 2_000_000:
                    raise OverflowError("paired exception budget")
                pair = d.apply(residual, other)
                # Sharing requires the original switch off and target bit on
                # whenever any other original exception could cause a miss.
                if pair and (not switch or d.apply(pair, d.literal(switch.bit_length()))
                             or d.apply(pair, d.literal(-b.bit_length()))):
                    personal |= b
                    break
    shared = outputs & ~personal
    if personal.bit_count() + bool(shared) > free.bit_count():
        return None
    donors = iter(bits(free))
    individual = tuple((b, next(donors)) for b in bits(personal))
    return Plan(switch, shared, next(donors) if shared else 0, individual)


class PairIndex:
    """Trusted guarded spelling graph with a distinguished main root."""

    def __init__(self, n, ids, graph, masks, stats):
        if not __debug__:
            raise RuntimeError("verification requires assertions")
        self.d = d = Diagram(n)
        self.ids = dict(ids)
        self.primary, reached = d.reveals(ids[b"main"], graph, masks)
        self.lower = d.moment(self.primary)
        self.joint = 1 << union(masks).bit_count()
        self.exceptions = d.exceptions(graph, masks, self.primary, reached)
        if sum(map(len, self.exceptions)) > 1_000_000:
            raise OverflowError("exception table budget")
        self.available = hidden(d, graph, masks, self.exceptions, self.primary)
        stats["possible_roots"] = sum(bool(p) for p in self.exceptions)
        stats["pair_tests"] = 0
        stats["attempts"] = stats["feasible"] = 0
        self.plan = None
        for s in (0, *bits(self.available)):
            stats["attempts"] += 1
            plan = candidate(d, self.primary, self.exceptions, self.available, s, stats)
            if plan is not None:
                stats["feasible"] += 1
                score = len(plan.individual) + bool(plan.shared), s
                if self.plan is None or score < best:
                    best, self.plan = score, plan
        if self.plan is not None:
            self.labels = LabelIndex(d, self.primary)
            assert self.labels.size == self.lower

    def check(self, x):
        if self.plan is None:
            raise ValueError("no certified two-address plan")
        if not 0 <= x < 1 << self.d.n:
            raise ValueError("source outside the file product")

    def rank(self, x):
        self.check(x)
        return self.labels.rank(x & revealed(self.d, self.primary, x))

    def anchor(self, k):
        if self.plan is None:
            raise ValueError("no certified two-address plan")
        label = self.labels.read(k)
        return label | (self.plan.fill(label) & ~revealed(self.d, self.primary, label))

    def addresses(self, x):
        """One ordered pair for all roots. Both entries may coincide."""
        self.check(x)
        return self.rank(x), self.rank(self.plan.adjust(x))

    def side(self, name, x):
        """Select the second entry exactly when the first misses the trace."""
        self.check(x)
        row = self.exceptions[self.ids[name]]
        wrong = x ^ self.plan.fill(x)
        return int(any(b & wrong and value(self.d, v, x) for b, v in row.items()))
