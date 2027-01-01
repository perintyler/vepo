"""Select distinct occurrence vectors within a band of physical distances."""

from collections import defaultdict
from graphlib import CycleError, TopologicalSorter
from heapq import heapify, heappop, heappush

from effect_prices import witness
from effect_spectrum import Budget, EffectSpectrum, formula
from migration_check import require
from repair_rules import labels, toggle, valid
from route_components import closure
from spectrum_circuit import Circuit, Edge, UNIT


def pins(model):
    return {(i if v else -i,) for i, v in model.items()}


def interval_order(start, rows, chunks, work):
    """Certify connected hidden fibers whose steps change distance by at most one."""
    raw, pay, flags = formula(start, pins(start), rows, {}, chunks, work)
    reduced, variables, _, rep = closure(raw, pay | set(flags), work)
    hidden = variables - {abs(rep[i]) for i in flags if i in rep}
    costs = defaultdict(int)
    for i in pay:
        if i in rep:
            costs[abs(rep[i])] += 1 if rep[i] > 0 else -1
    graph = TopologicalSorter()
    for i in sorted(hidden):
        if abs(costs[i]) > 1:
            raise OverflowError("weighted hidden class")
        graph.add(i)
        graph.add(-i)
    for clause in sorted(map(sorted, reduced)):
        work.charge("lit", len(clause), 2000000)
        terms = [i for i in clause if abs(i) in hidden]
        if len(terms) > 2:
            raise OverflowError("hidden width")
        if len(terms) == 2:
            a, b = terms
            graph.add(a, -b)
            graph.add(b, -a)
    try:
        return tuple(reversed(list(graph.static_order()))), rep
    except CycleError as exc:
        raise OverflowError("hidden cycle") from exc


class Prefix:
    """Condition a labelled proof DAG while sharing immutable arithmetic results."""

    def __init__(self, start, rows, chunks, cap, work, compiler=None):
        self.spectrum = z = (compiler or EffectSpectrum)(start, pins(start), rows, {}, chunks)
        require(z.counts)
        self.work, self.cap = work, cap
        self.donor = labels(start, {j: q for j, (_, q, _) in enumerate(chunks)})
        self.proof = z.circuit
        self.root = self.proof.root
        self.index = Circuit(work)
        self.index.values = {0: [1]}
        self.value = {0: UNIT}
        self.users = defaultdict(set)
        self.hook = defaultdict(list)
        self.fixed = set()
        for p in self.proof.live:
            op, a, b, _ = self.proof.proofs[p]
            self.users[a.proof].add(p)
            if op == "lit":
                self.hook[b].append(p)
            else:
                self.users[b.proof].add(p)
            self.value[p] = self.evaluate(p)
        self.cache = self.count()
        require(self.cache == (sum(z.counts.values()), sum(n for k, n in z.counts.items() if k <= cap)))

    def evaluate(self, p):
        """Store extra shift relative to the original node. None is the zero polynomial."""
        op, a, b, base = self.proof.proofs[p]
        x = self.value[a.proof]
        if op == "lit":
            return None if -b in self.fixed else x
        y = self.value[b.proof]
        if op == "mul":
            if x is None or y is None:
                return None
            gate = x.gate or y.gate
            if x.gate and y.gate:
                gate = self.index._gate(True, (x.gate, 0), (y.gate, 0))
            return Edge(gate, x.shift+y.shift, 0)
        require(op == "add")
        if x is not None:
            x = x.moved(a.shift-base)
        if y is not None:
            y = y.moved(b.shift-base)
        if x is None or y is None:
            return x or y
        fee = min(x.shift, y.shift)
        gate = self.index._gate(False, (x.gate, x.shift-fee), (y.gate, y.shift-fee))
        return Edge(gate, fee, 0)

    def count(self):
        edge = self.value[self.root.proof]
        if edge is None:
            return 0, 0
        index = self.index
        needed, stack = set(), [edge.gate]
        while stack:
            i = stack.pop()
            if i not in index.values and i not in needed:
                needed.add(i)
                stack.extend(p for p, _ in index.gates[i][1:])
        for i in sorted(needed):
            self.work.charge("live", 1)
            index.values[i] = index._evaluate(i)
        row = index.values[edge.gate]
        bound = max(0, self.cap-self.root.shift-edge.shift+1)
        self.work.charge("slice", len(row))
        return sum(row), sum(row[:bound])

    def trial(self, j, active):
        """Propagate changed signatures in proof order. Roll back only the latest trial."""
        delta = active != (j in self.donor)
        if j not in self.spectrum.signs:
            return (self.cache if delta == (j in self.spectrum.on) else (0, 0)), None
        t = self.spectrum.signs[j] * (1 if delta else -1)
        if t in self.fixed:
            return self.cache, None
        if -t in self.fixed:
            return (0, 0), None
        self.fixed.add(t)
        todo = list(self.hook[-t])
        seen = set(todo)
        heapify(todo)
        undo = []
        while todo:
            p = heappop(todo)
            self.work.charge("updates", 1)
            value = self.evaluate(p)
            if value == self.value[p]:
                continue
            undo.append((p, self.value[p]))
            self.value[p] = value
            for q in self.users[p]:
                if q not in seen:
                    seen.add(q)
                    heappush(todo, q)
        prior = self.cache
        self.cache = self.count()
        return self.cache, (t, prior, undo)

    def undo(self, change):
        if change is not None:
            t, self.cache, values = change
            self.fixed.remove(t)
            self.value.update(values)

    def distance(self, active):
        return self.spectrum.address(active ^ self.donor, self.work)[0]


def intersection(a, b):
    # A fiber interval cannot miss the requested band on both sides.
    require(a[0] == b[0])
    size = a[1]+b[1]-a[0]
    require(0 <= size <= a[0])
    return size


def select(start, end, rows, chunks, low, high, rank, out, compiler=None):
    """Return a physical witness for the requested visible rank, defaulting to the middle."""
    distance = sum(start[i] != end[i] for i in start)
    require(0 <= low <= high <= distance)
    require(pins(start) & pins(end) <= rows)
    order, rep = interval_order(start, rows, chunks, out.setdefault("proof", Budget()))
    left = Prefix(start, rows, chunks, high, out.setdefault("forward", Budget()), compiler)
    right = Prefix(end, rows, chunks, distance-low, out.setdefault("reverse", Budget()), compiler)
    out.update(left=left.spectrum.work, right=right.spectrum.work)
    n = out["volume"] = intersection(left.cache, right.cache)
    if not n:
        return None
    if rank is None:
        rank = n//2
    if type(rank) is not int or not 0 <= rank < n:
        raise ValueError("invalid observation rank")
    out["rank"] = rank
    active = set()
    for j in range(len(chunks)):
        a, x = left.trial(j, False)
        b, y = right.trial(j, False)
        absent = intersection(a, b)
        require(absent <= n)
        if rank < absent:
            n = absent
        else:
            rank -= absent
            n -= absent
            active.add(j)
            left.undo(x)
            right.undo(y)
            a, _ = left.trial(j, True)
            b, _ = right.trial(j, True)
            require(intersection(a, b) == n)
    require(rank == 0 and n == 1)
    lo, hi = left.distance(active), distance-right.distance(active)
    return realize(start, end, rows, chunks, low, high, order, rep, active, lo, hi, out)


def realize(start, end, rows, chunks, low, high, order, rep, active, lo, hi, out):
    """Interpolate between extremal physical lifts of a single observation."""
    distance = sum(start[i] != end[i] for i in start)
    target = max(low, lo)
    require(target <= min(high, hi))
    out.update(active=sorted(active), lo=lo, hi=hi, target=target)
    obs = {j: q for j, (_, q, _) in enumerate(chunks)}

    def physical(source, degree):
        _, before, after, work = witness(source, pins(source), rows, {}, chunks,
                                          labels(source, obs) ^ active, degree)
        require(before == source and valid(after, rows) and labels(after, obs) == active)
        return after, work

    first, out["minwork"] = physical(start, lo)
    last, out["maxwork"] = physical(end, distance-hi)
    groups = defaultdict(set)
    for i in start:
        if first[i] != last[i]:
            groups[rep[i] if last[i] != start[i] else -rep[i]].add(i)
    require(set(groups) <= set(order))
    for t in order:
        if sum(start[i] != first[i] for i in start) == target:
            break
        if t in groups:
            first = toggle(first, groups[t])
            require(valid(first, rows) and labels(first, obs) == active)
    require(sum(start[i] != first[i] for i in start) == target)
    return first
