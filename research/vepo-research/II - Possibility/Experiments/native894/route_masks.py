"""Top-down decision compilation over interned signed subclauses."""

from collections import Counter, defaultdict
from heapq import heapify, heappop, heappush
from itertools import combinations

from migration_check import require
from route_branch import Compiler
from spectrum_circuit import UNIT


def priorities(V, rows, visible, w):
    """Make each hidden boundary a clique, then choose busy BFS tree vertices."""
    g = {i: set() for i in V}
    for c in rows:
        w.charge("projected", len(c) ** 2, 2000000)
        q = set(map(abs, c))
        for i in q:
            g[i] |= q - {i}

    def components(s):
        s = set(s)
        parts = []
        while s:
            todo = [min(s)]
            s.remove(todo[0])
            for i in todo:
                w.charge("partition", 1 + len(g[i]))
                new = g[i] & s
                s -= new
                todo.extend(new)
            parts.append(set(todo))
        return parts

    for part in components(V - visible):
        nbr = set().union(*(g[i] for i in part)) & visible
        w.charge("projected", len(nbr) ** 2, 2000000)
        for i in nbr:
            g[i] |= nbr - {i}
    for i in visible:
        g[i] &= visible
    result = dict.fromkeys(V, 0)

    def walk(s, d):
        if d > 200:
            raise OverflowError("separator depth")
        if len(s) <= 12:
            for i in s:
                result[i] = d
            return
        a = {i: g[i] & s for i in s}
        n = len(s)
        size = n + sum(map(len, a.values()))

        def bfs(v):
            w.charge("bfs", size)
            dist = {v: 0}
            todo = [v]
            parent = {}
            for i in todo:
                for j in sorted(a[i]):
                    if j not in dist:
                        parent[j] = i
                        dist[j] = dist[i] + 1
                        todo.append(j)
            return (dist, todo, parent)

        def traffic():
            score = Counter()
            ordered = sorted(s)
            for j in range(8):
                _, seq, p = bfs(ordered[j * n // 8])
                mass = Counter()
                for i in reversed(seq[1:]):
                    score[i] += mass[i]
                    mass[p[i]] += 1 + mass[i]
            return {max(s, key=lambda i: (score[i], len(a[i]), -i))}

        C = traffic()
        for i in C:
            result[i] = d
        for part in components(s - C):
            walk(part, d + 1)

    for part in components(visible):
        walk(part, 0)
    return result


def indices(m):
    while m:
        b = m & -m
        yield (b.bit_length() - 1)
        m ^= b


def words(m):
    return (m.bit_length() + 63) // 64


class Masks(Compiler):
    """Compile a fixed unary cost vector. Forced labels and fees stay on incoming edges."""

    def solve(self, variables, rows, depth=0):
        if len(variables) > 8192:
            raise OverflowError("mask variables")
        self.ids = sorted(variables)
        self.bit = {v: 1 << i for i, v in enumerate(self.ids)}
        self.show = sum((self.bit[v] for v in self.visible))
        universe = set()
        w = self.work
        for row in sorted(rows):
            if len(row) > 8:
                raise OverflowError("mask arity")
            require(len(row) >= 2 and len(set(map(abs, row))) == len(row))
            for k in range(2, len(row) + 1):
                for c in combinations(row, k):
                    w.charge("subsets", 1)
                    if len(universe) >= 8192 and c not in universe:
                        raise OverflowError("mask rows")
                    universe.add(c)
        self.priority = priorities(variables, rows, self.visible, self.work)
        rowid = {c: j for j, c in enumerate(sorted(universe))}
        self.scope = []
        self.pos = defaultdict(int)
        self.drop = {}
        self.inc = []
        self.neighbors = []
        for c, j in rowid.items():
            w.charge("primal", len(c) ** 2, 2000000)
            scope = sum((self.bit[abs(t)] for t in c))
            w.charge("storage", words(scope) + 3 * len(c), 2000000)
            self.scope.append(scope)
            for t in c:
                s = tuple((u for u in c if u != t))
                self.drop[j, t] = (0, s[0]) if len(s) == 1 else (1 << rowid[s], 0)
                if len(s) > 1:
                    w.charge("storage", 1 + rowid[s] // 64, 2000000)
                self.pos[t] |= 1 << j
        for i in self.ids:
            self.inc.append(self.pos[i] | self.pos[-i])
            self.neighbors.append({})
            w.charge("storage", words(self.inc[-1]) * 3, 2000000)
        return self.visit((1 << len(variables)) - 1, sum(1 << rowid[c] for c in set(rows)), 0)

    def split(self, V, R):
        """Flood through incident rows once, including free singleton variables."""
        seen = 0
        parts = []
        while V:
            todo = V & -V
            block = rows = 0
            V ^= todo
            while todo:
                first = todo & -todo
                j = first.bit_length() - 1
                todo ^= first
                block |= first
                rows |= self.inc[j] & R
                for k in indices(self.inc[j] & R & ~seen):
                    todo |= self.scope[k] & V
                    V &= ~self.scope[k]
                seen |= rows
            parts.append((block, rows))
        require(seen == R)
        return sorted(parts, key=lambda p: (-p[0].bit_count(), p[0] & -p[0]))

    def visit(self, V, R, d):
        """Cache exact variable and signed subclause sets after unit closure."""
        if not V:
            require(not R)
            return UNIT
        if d > 200:
            raise OverflowError("branch depth")
        w = self.work
        w["depth"] = max(w["depth"], d)
        k = (V, R)
        if k not in self.memo:
            w.charge("memo", 1, 100000)
            w.charge("residual", words(V) + words(R), 2000000)
            w.charge("components", V.bit_count())
            w.charge("visits", R.bit_count())
            w.charge("row_lanes", words(R) * V.bit_count())
            w.charge("var_lanes", words(V) * R.bit_count())
            parts = self.split(V, R)
            self.memo[k] = self.build_masks(V, R, d, parts)
        return self.memo[k]

    def degree(self, j, R):
        """Break ties by local neighborhood size, then by increasing variable ID."""
        mask = R & self.inc[j]
        cache = self.neighbors[j]
        if mask not in cache:
            self.work.charge("adjacency", 1, 100000)
            out = 0
            for k in indices(mask):
                out |= self.scope[k]
            self.work.charge("storage", words(mask) + words(out), 2000000)
            cache[mask] = out.bit_count()
        return (-self.priority[self.ids[j]], cache[mask])

    def descend(self, V, R, t, d):
        """Cancel satisfied clauses and propagate every newly shortened unit."""
        stack = [t]
        fixed = set()
        w = self.work
        while stack:
            t = stack.pop()
            if -t in fixed:
                return None
            if t in fixed:
                continue
            fixed.add(t)
            bit = self.bit[abs(t)]
            require(bit & V)
            V ^= bit
            mask = R & self.pos[-t]
            w.charge("shrinks", mask.bit_count() + 1)
            w.charge("unit_lanes", words(R) * (1 + mask.bit_count()))
            R &= ~(self.pos[t] | self.pos[-t])
            for j in indices(mask):
                row, unit = self.drop[j, -t]
                if unit:
                    stack.append(unit)
                else:
                    R |= row
        edge = self.visit(V, R, d + 1)
        if edge is not None:
            for t in sorted(fixed):
                edge = edge.moved(self.cost[t])
                if abs(t) in self.visible:
                    edge = self.circuit.label(edge, t)
        return edge

    def build_masks(self, V, R, d, parts):
        if len(parts) > 1:
            heap = []
            for i, (S, T) in enumerate(parts):
                edge = self.visit(S, T, d + 1)
                if edge is None:
                    return None
                heap.append((S.bit_count(), i, edge))
            heapify(heap)
            while len(heap) > 1:
                a, i, x = heappop(heap)
                b, j, y = heappop(heap)
                heappush(heap, (a + b, min(i, j), self.circuit.times(x, y)))
            return heap[0][2]
        j = max(indices(V & self.show or V), key=lambda i: self.degree(i, R))
        v = self.ids[j]
        a, b = [self.descend(V, R, t, d) for t in (-v, v)]
        if a is None or b is None:
            return a or b
        if v in self.visible:
            return self.circuit.plus(a, b)
        # Hidden witnesses all project to the same empty visible assignment.
        require(not a.proof and not b.proof)
        return UNIT.moved(min(a.shift, b.shift))
