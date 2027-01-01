"""Factor independent choices before evaluating distance coefficients."""

from collections import Counter, defaultdict
from heapq import heapify, heappop, heappush
from typing import NamedTuple

from effect_spectrum import Budget, Histograms, formula
from migration_check import require
from nearest_reduce import Infeasible, elimination_order, reduce_formula
from spectrum_circuit import Circuit, Edge


class Recipe(Circuit):
    """Keep labelled proofs and degree shifts. Defer all arithmetic until factoring."""

    def _gate(self, product, a, b):
        return 0

    def reachable(self, root):
        seen = set()
        todo = [root.proof]
        while todo:
            p = todo.pop()
            if p and p not in seen:
                seen.add(p)
                op, a, b, _ = self.proofs[p]
                todo.append(a.proof)
                if op != "lit":
                    todo.append(b.proof)
        self.work["liveproof"] = len(seen)
        return sorted(seen)


class Coefficients(Circuit):
    """Add terminal binomial polynomials to the existing arithmetic evaluator."""

    def __init__(self, work):
        super().__init__(work)
        self.powers = {}
        self.params = {}

    def power(self, k, step):
        key = k, step
        if key not in self.powers:
            self.work.charge("gates", 1, 160000)
            gate = len(self.gates)
            # The reachability walk needs no arithmetic dependencies besides unit.
            self.gates.append((True, (0, 0), (0, 0)))
            self.params[gate] = key
            self.powers[key] = gate
        return self.powers[key]

    def _evaluate(self, gate):
        if gate not in self.params:
            return super()._evaluate(gate)
        k, step = self.params[gate]
        if k >= 8192:
            raise OverflowError("binomial degree or count")
        self.work.charge("choose", k+1)
        row = self._allocate(k*step+1)
        if not step:
            row[0] = 1 << k
        else:
            row[0] = 1
            for j in range(1, k+1):
                row[j*step] = row[(j-1)*step]*(k+1-j)//j
        return row


class Mark(NamedTuple):
    gate: int
    proof: int
    shift: int
    bits: int


class Builder:
    """A subfamily has a fixed positive mask and a multiset of residual choices."""

    def __init__(self, index):
        self.work = index.arithmetic
        self.nodes = index.nodes
        self.circuit = index.circuit
        self.bits = {v: 1 << j for j, v in enumerate(index.names)}
        self.span = [0]
        self.gates = [0]
        self.pool = {}

    def intern(self, op, a, b):
        if b < a:
            a, b = b, a
        key = op, a, b
        if key in self.pool:
            self.work.charge("reuse", 1)
            return self.pool[key]
        self.work.charge("nodes", 1, 200000)
        ident = self.pool[key] = len(self.nodes)
        self.nodes.append(key)
        self.gates.append(self.circuit._gate(op == "mul", (a.gate, a.shift), (b.gate, b.shift)))
        left, right = self.span[a.proof]+a.shift, self.span[b.proof]+b.shift
        self.span.append(max(left, right) if op == "add" else left+right)
        return ident

    def group(self, ids):
        by_step = defaultdict(list)
        rest = []
        self.work.charge("classify", len(ids))
        for p in ids:
            op, a, b = self.nodes[p]
            if op == "add" and not a.proof and not b.proof:
                require(a.shift == 0)
                by_step[b.shift].append(p)
            else:
                rest.append(p)
        for step, choices in sorted(by_step.items()):
            k = len(choices)
            if k == 1:
                rest.extend(choices)
                continue
            labels = tuple(sorted((self.nodes[p][1].bits, self.nodes[p][2].bits) for p in choices))
            key = "power", labels, step
            if key not in self.pool:
                self.work.charge("nodes", 1, 200000)
                self.work.charge("power", 1)
                self.work.charge("grouped", k)
                self.pool[key] = len(self.nodes)
                self.nodes.append(key)
                self.span.append(step*k)
                self.gates.append(self.circuit.power(k, step))
            rest.append(self.pool[key])
        return rest

    def edge(self, ids, shift, mask):
        if not ids:
            return Mark(0, 0, shift, mask)
        heap = [(self.span[i], i) for i in self.group(ids)]
        heapify(heap)
        while len(heap) > 1:
            self.work.charge("join", len(heap).bit_length())
            _, i = heappop(heap)
            _, j = heappop(heap)
            p = self.intern("mul", Mark(self.gates[i], i, 0, 0), Mark(self.gates[j], j, 0, 0))
            heappush(heap, (self.span[p], p))
        p = heap[0][1]
        return Mark(self.gates[p], p, shift, mask)

    def factor(self, recipe, root):
        done = {0: ((), 0)}
        for p in recipe.reachable(root):
            self.work.charge("live", 1)
            op, x, y, base = recipe.proofs[p]
            left, m = done[x.proof]
            if op == "lit":
                done[p] = left, m | self.bits.get(y, 0)
                continue
            right, n = done[y.proof]
            self.work.charge("terms", len(left)+len(right))
            if op == "mul":
                require(not m & n)
                done[p] = left+right, m | n
            else:
                # Distributivity preserves multiplicity even if the residuals agree.
                a, b = Counter(left), Counter(right)
                common = a & b
                self.work.charge("extracted", sum(common.values()))
                mask = m & n
                u = self.edge(list((a-common).elements()), x.shift-base, m ^ mask)
                v = self.edge(list((b-common).elements()), y.shift-base, n ^ mask)
                ident = self.intern("add", u, v)
                done[p] = tuple(common.elements())+(ident,), mask
        ids, mask = done[root.proof]
        return self.edge(ids, root.shift, mask)


class FactoredProof:
    """Compile labelled choices without evaluating any population counts."""

    def __init__(self, model, base, final, callers, chunks, delay=2):
        require(type(delay) is int and 0 <= delay <= 16000)
        self.work = Budget()
        self.arithmetic = Budget()
        self.size = len(chunks)
        self.root = None
        rows, payments, flags = formula(model, base, final, callers, chunks, self.work)
        try:
            simple, visible, fixed, expand = reduce_formula(rows, set(flags), self.work)
            if len(visible) > 8192:
                raise OverflowError("visible mask")
            self.names = sorted(visible)
            self.on = {j for i, j in flags.items() if i in fixed}
            self.signs = {j: expand[i] for i, j in flags.items() if i in expand}
            cost = Counter(expand[i] for i in payments if i in expand)
            seq = elimination_order(simple, visible, expand, self.work, delay)
            recipe = Recipe(self.work)
            root = Histograms(seq, recipe, self.work).compile(seq, simple, visible, cost, len(payments & fixed))
        except Infeasible:
            return
        self.nodes = [None]
        self.circuit = Coefficients(self.arithmetic)
        self.root = Builder(self).factor(recipe, root)

    def expand(self, mask):
        require(0 <= mask < 1 << len(self.names))
        signs = {i if mask & (1 << j) else -i for j, i in enumerate(self.names)}
        return frozenset(self.on | {j for j, s in self.signs.items() if s in signs})


class FactoredSpectrum(FactoredProof):
    """Distance counts over distinct visible edits, without order-dependent ranks."""

    def __init__(self, model, base, final, callers, chunks, delay=2):
        super().__init__(model, base, final, callers, chunks, delay)
        self.counts = {}
        if self.root is not None:
            self.counts = self.circuit.finish(Edge(self.root.gate, self.root.shift, 0))
