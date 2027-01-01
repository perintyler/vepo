"""Closest common observation or physical state between two donor fibers."""

from collections import Counter
from typing import NamedTuple

from attached_rules import TRUE
from diagonal_runs import RunProof
from effect_prices import witness
from effect_spectrum import formula
from migration_check import require
from nearest_reduce import Infeasible, elimination_order, reduce_formula
from repair_rules import labels, valid
from response_diagram import Responses


class Bridge(NamedTuple):
    physical: bool
    runs: tuple
    pair: tuple
    changes: frozenset

    @property
    def radius(self):
        return max(self.pair)


def combined(x, y, base, final, chunks, physical, work):
    """Share final bits. Each donor has private starting and payment auxiliaries."""
    require(x.keys() == y.keys())
    first, paid, flags = formula(x, base, final, {}, chunks, work)
    second, other, redundant = formula(y, base, final, {}, chunks, work)
    offset = 1+max(max(x, default=0), max(paid, default=0), max(flags, default=0),
                   max((abs(i) for c in first for i in c), default=0))

    def move(t):
        i = abs(t)
        if i in x:
            return -t if x[i] != y[i] else t
        if offset+i >= TRUE:
            raise OverflowError("paired variable IDs")
        return (i+offset) if t > 0 else -(i+offset)

    # With empty caller restrictions, each final flag occurs only in its definition.
    # Starting observations have already been pinned independently on both sides.
    tail = {frozenset(map(move, c)) for c in second if not any(abs(t) in redundant for t in c)}
    if physical:
        first = {c for c in first if not any(abs(t) in flags for t in c)}
        flags = {i: i for i in x}
    return first | tail, (paid, set(map(move, other))), flags


class Paired:
    """Each table key gives two normalized functions on a common feasible domain."""

    def __init__(self, seq, work):
        self.work = work
        self.dd = Responses(seq, work)
        self.proof = RunProof(work)
        self.buckets = [[] for _ in range(len(seq)+1)]

    def put(self, table, after=-1):
        if not table:
            raise Infeasible("empty paired response")
        self.work.charge("factors", 1, 2000000)
        level = min(self.dd.level[n] for key in table for n in key)
        require(level > after)
        self.buckets[level].append(table)

    def add(self, table, edges, left, right, mark=0):
        (i, x), (j, y) = edges
        require(bool(i) == bool(j))
        if i:
            self.work.charge("arrivals", 1, 2000000)
            table.setdefault((i, j), []).append((left, right, x, y, mark))

    def join(self, left, right):
        table = {}
        for first, a in left.items():
            self.work.charge("products", len(right), 2000000)
            for second, b in right.items():
                edges = [self.dd.minimum([([(i, 0), (j, 0)], 0)]) for i, j in zip(first, second)]
                self.add(table, edges, a, b)
        return {k: self.proof.union(v) for k, v in table.items()}

    def project(self, level, i, exposed, costs):
        unit = self.proof.unit
        parts = self.buckets[level] or [{(1, 1): unit}]
        self.buckets[level] = []
        while len(parts) > 1:
            self.work.charge("sort", len(parts))
            parts.sort(key=len, reverse=True)
            parts.append(self.join(parts.pop(), parts.pop()))
        table = {}
        for key, child in parts[0].items():
            pairs = [self.dd.split(n, level) for n in key]
            if exposed:
                # The two distances must describe the same protected assignment.
                for sign, branch in [(-i, 0), (i, 1)]:
                    edges = [(p[branch][0], p[branch][1]+c[sign]) for p, c in zip(pairs, costs)]
                    self.add(table, edges, child, unit, 1 << i if sign > 0 else 0)
            else:
                edges = [self.dd.minimum([([lo], c[-i]), ([hi], c[i])])
                         for (lo, hi), c in zip(pairs, costs)]
                self.add(table, edges, child, unit)
        self.put({k: self.proof.union(v) for k, v in table.items()}, level)

    def compile(self, seq, rows, visible, costs, fixed):
        for c in sorted(map(sorted, rows)):
            node, fee = self.dd.clause(c)
            if not node:
                raise Infeasible("empty clause")
            self.put({(node, node): self.proof.leaf(fee, fee)})
        for level, i in enumerate(seq):
            self.project(level, i, i in visible, costs)
        answer = {(1, 1): self.proof.leaf(*fixed)}
        for part in sorted(self.buckets[-1], key=lambda d: self.proof.size(d[1, 1])):
            answer = self.join(answer, part)
        return answer[1, 1]


def closest(x, y, base, final, chunks, physical, work, delay=2):
    """Return one minimum-radius bridge and the complete Pareto set as diagonal runs."""
    require(type(physical) is bool and type(delay) is int and 0 <= delay <= 16000)
    rows, payments, flags = combined(x, y, base, final, chunks, physical, work)
    try:
        rows, visible, fixed, rep = reduce_formula(rows, set(flags), work)
        if max(visible, default=0) >= 8192:
            raise OverflowError("paired mask")
        seq = elimination_order(rows, visible, rep, work, delay)
        fees = [Counter(rep[abs(t)] if t > 0 else -rep[-t] for t in p if abs(t) in rep)
                for p in payments]
        compiler = Paired(seq, work)
        root = compiler.compile(seq, rows, visible, fees, [len(p & fixed) for p in payments])
    except Infeasible:
        return None
    proof = compiler.proof
    pair = proof.closest(root)
    mask = proof.trace(root, *pair)

    def positive(i):
        if i in rep:
            return bool(mask >> abs(rep[i]) & 1) == (rep[i] > 0)
        require(i in fixed or -i in fixed)
        return i in fixed

    changes = frozenset(j for i, j in flags.items() if positive(i))
    return Bridge(physical, tuple(proof.runs[root]), pair, changes)


def recover(x, y, base, final, chunks, bridge):
    """Independently realize both costs with the selected observations or physical bits."""
    obs = {i: q for i, (_, q, _) in enumerate(chunks)}
    hard = set(final)
    if bridge.physical:
        selected = {i: x[i] != (i in bridge.changes) for i in x}
        active = labels(selected, obs)
        hard.update((i if v else -i,) for i, v in selected.items())
    else:
        active = labels(x, obs) ^ bridge.changes
    sides = []
    for donor, distance in zip([x, y], bridge.pair, strict=True):
        changes = labels(donor, obs) ^ active
        bill, start, end, work = witness(donor, base, hard, {}, chunks, changes, distance)
        require(valid(start, base) and valid(end, hard))
        require(labels(start, obs) == labels(donor, obs) and labels(end, obs) == active)
        require(sum(start[i] != end[i] for i in x) == distance)
        sides.append((start, end, bill, work))
    return sides
