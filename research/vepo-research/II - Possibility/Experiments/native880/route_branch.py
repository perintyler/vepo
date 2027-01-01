"""Compile weighted projected choices by visible branching and component caching."""

from collections import Counter, defaultdict
from heapq import heapify, heappop, heappush

from effect_spectrum import Budget, EffectSpectrum, formula
from migration_check import require
from nearest_reduce import Infeasible
from preference_cores import simplify_units
from route_components import closure
from spectrum_circuit import Circuit, UNIT


def partition(variables, rows, work):
    """Include unconstrained variables as singleton components."""
    if len(variables) > 8192:
        raise OverflowError("branch variables")
    graph = {i: set() for i in variables}
    for row in rows:
        work.charge("primal", len(row)**2, 2000000)
        scope = set(map(abs, row))
        for i in scope:
            graph[i].update(scope-{i})
    parts = []
    rest = set(variables)
    work.charge("components", len(rest))
    for v in sorted(variables):
        if v not in rest:
            continue
        stack = [v]
        rest.remove(v)
        block = {v}
        while stack:
            i = stack.pop()
            for j in graph[i] & rest:
                stack.append(j)
                block.add(j)
                rest.remove(j)
        parts.append(block)
    return graph, sorted(parts, key=lambda b: (-len(b), min(b)))


class Compiler:
    """Memo entries exclude all incoming unit costs and forced literal labels."""

    def __init__(self, circuit, visible, cost):
        self.circuit = circuit
        self.work = circuit.work
        self.visible = visible
        self.cost = cost
        self.memo = {}

    def branch(self, variables, rows, literal, depth):
        state = simplify_units([(literal,), *rows], self.work)
        if state is None:
            return None
        fixed, rest = state
        require(literal in fixed)
        edge = self.solve(variables-set(map(abs, fixed)), frozenset(rest), depth+1)
        if edge is None:
            return None
        for t in sorted(fixed):
            edge = edge.moved(self.cost[t])
            if abs(t) in self.visible:
                edge = self.circuit.label(edge, t)
        return edge

    def solve(self, variables, rows, depth=0):
        if not variables:
            require(not rows)
            return UNIT
        if depth > 200:
            raise OverflowError("branch depth")
        self.work["depth"] = max(depth, self.work["depth"])
        key = frozenset(variables), rows
        if key not in self.memo:
            self.work.charge("memo", 1, 100000)
            self.work.charge("residual", len(variables)+sum(map(len, rows)), 2000000)
            self.memo[key] = self.build(variables, rows, depth)
        return self.memo[key]

    def build(self, variables, rows, depth):
        graph, parts = partition(variables, rows, self.work)
        if len(parts) > 1:
            owner = {i: j for j, block in enumerate(parts) for i in block}
            sub = defaultdict(set)
            for row in rows:
                sub[owner[abs(row[0])]].add(row)
            heap = []
            for j, block in enumerate(parts):
                edge = self.solve(block, frozenset(sub[j]), depth+1)
                if edge is None:
                    return None
                heap.append((len(block), j, edge))
            heapify(heap)
            while len(heap) > 1:
                a, i, x = heappop(heap)
                b, j, y = heappop(heap)
                heappush(heap, (a+b, min(i, j), self.circuit.times(x, y)))
            return heap[0][2]

        pivot = min((variables & self.visible) or variables, key=lambda i: (-len(graph[i]), i))
        low, high = [self.branch(variables, rows, t, depth) for t in (-pivot, pivot)]
        if low is None or high is None:
            return low or high
        if pivot in self.visible:
            return self.circuit.plus(low, high)
        # Hidden alternatives are witnesses of one empty output, even on ties.
        require(not low.proof and not high.proof)
        return UNIT.moved(min(low.shift, high.shift))


class BranchSpectrum(EffectSpectrum):
    """A drop-in directional spectrum for a fixed physical start."""

    def __init__(self, model, base, final, callers, chunks):
        require(not callers and set(base) == {(i if v else -i,) for i, v in model.items()})
        self.work = work = Budget()
        raw, pay, flags = formula(model, base, final, callers, chunks, work)
        rows, variables, fixed, rep = closure(raw, pay | set(flags), work)
        self.signs = {j: rep[i] for i, j in flags.items() if i in rep}
        self.visible = set(map(abs, self.signs.values()))
        self.on = {j for i, j in flags.items() if i in fixed}
        cost = Counter(rep[i] for i in pay if i in rep)
        self.circuit = Circuit(work)
        compiler = Compiler(self.circuit, self.visible, cost)
        edge = compiler.solve(variables, frozenset(tuple(sorted(c)) for c in rows))
        if edge is None:
            raise Infeasible("empty route spectrum")
        self.counts = self.circuit.finish(edge.moved(len(pay & fixed)))
