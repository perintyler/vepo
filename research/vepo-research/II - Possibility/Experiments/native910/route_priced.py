"""Compile the two extreme distances of every visible observation together."""

from collections import defaultdict
from types import SimpleNamespace
from typing import NamedTuple

from effect_spectrum import Budget, EffectSpectrum, formula
from migration_check import require
from repair_rules import labels
from route_address import interval_order, pins
from route_components import closure
from route_masks import Masks, indices
from route_suffix import SuffixIndex, structure
from spectrum_circuit import UNIT, Edge


class Projection:
    """Expand signed change literals after quotienting equivalent flags."""
    _expand = EffectSpectrum._expand


class Twin(NamedTuple):
    first: Edge
    last: Edge

    def moved(self, fees):
        return Twin(*(e.moved(p) for e, p in zip(self, fees, strict=True)))


class DualMasks(Masks):
    """When only hidden variables remain, the two minima need separate witnesses."""

    def visit(self, V, R, d):
        if not V:
            require(not R)
            return Twin(UNIT, UNIT)
        return super().visit(V, R, d)

    def build_masks(self, V, R, d, parts):
        if len(parts) > 1 or V & self.show:
            return super().build_masks(V, R, d, parts)
        j = max(indices(V), key=lambda i: self.degree(i, R))
        v = self.ids[j]
        a, b = [self.descend(V, R, t, d) for t in (-v, v)]
        if a is None or b is None:
            return a or b
        require(all((e.proof == 0 for e in a + b)))
        return Twin(*(UNIT.moved(min(x.shift, y.shift)) for x, y in zip(a, b)))


class TwinCircuit:
    """Keep identical ordered proof edges with independent normalized shifts."""

    def __init__(self, work):
        self.work = work
        self.both = [SimpleNamespace(proofs=[None]) for _ in range(2)]

    def add(self, op, a, b, fees):
        self.work.charge("proof", 1, 200000)
        p = len(self.both[0].proofs)
        for c, x, y, fee in zip(self.both, a, b, fees, strict=True):
            require(len(c.proofs) == p)
            if fee > 8192:
                raise OverflowError("shift")
            c.proofs.append((op, x, y, fee))
        return Twin(*(Edge(0, fee, p) for fee in fees))

    def label(self, a, t):
        return self.add("lit", a, (t, t), [x.shift for x in a])

    def times(self, a, b):
        if not a.first.proof:
            return b.moved([x.shift for x in a])
        if not b.first.proof:
            return a.moved([y.shift for y in b])
        return self.add("mul", a, b, [x.shift + y.shift for x, y in zip(a, b)])

    def plus(self, a, b):
        return self.add("add", a, b, [min(x.shift, y.shift) for x, y in zip(a, b)])

    def finalize(self, edge):
        seen = set()
        stack = [edge.first.proof]
        while stack:
            p = stack.pop()
            if p and p not in seen:
                seen.add(p)
                x = structure(self.both[0], p)
                require(x == structure(self.both[1], p))
                stack.append(x[1])
                if x[0] != "lit":
                    stack.append(x[2])
        live = sorted(seen)
        for c, e in zip(self.both, edge):
            c.live = live
            c.root = e
        return self.both


class Dual:
    """Certify the band interpolation before collapsing any hidden choices."""

    accept = SuffixIndex.accept

    def __init__(self, start, end, rows, chunks, low, high, out):
        require(pins(start) & pins(end) <= rows)
        self.distance = sum((start[i] != end[i] for i in start))
        require(0 <= low <= high <= self.distance)
        self.bounds = (high, self.distance - low)
        self.donor = labels(start, {j: q for j, (_, q, _) in enumerate(chunks)})
        self.order, self.rep = interval_order(start, rows, chunks, out.setdefault("certificate", Budget()))
        w = out.setdefault("dual", Budget())
        raw, pay, flags = formula(start, pins(start), rows, {}, chunks, w)
        require(pay == set(start))
        simple, V, fixed, rep = closure(raw, pay | set(flags), w)
        z = self.forward = Projection()
        z.signs = {j: rep[i] for i, j in flags.items() if i in rep}
        z.visible = set(map(abs, z.signs.values()))
        z.on = {j for i, j in flags.items() if i in fixed}
        costs = defaultdict(lambda: [0, 0])
        constant = [0, 0]
        for i in pay:
            for j, s in enumerate((1, 1 if start[i] == end[i] else -1)):
                if i in rep:
                    costs[s * rep[i]][j] += 1
                else:
                    require(i in fixed or -i in fixed)
                    constant[j] += int(s * i in fixed)
        circuit = TwinCircuit(w)
        compiler = DualMasks(circuit, z.visible, costs)
        root = compiler.solve(V, frozenset((tuple(sorted(c)) for c in simple)))
        require(root is not None)
        self.circuits = circuit.finalize(root.moved(constant))
        w["liveproof"] = len(self.circuits[0].live)
