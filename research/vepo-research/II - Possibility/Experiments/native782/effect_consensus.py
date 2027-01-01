"""Exact lexicographic medoids of a distance layer under an additive bill cap."""

from collections import Counter, defaultdict
from typing import NamedTuple

from effect_spectrum import Budget
from migration_check import require


class Winner(NamedTuple):
    loss: int
    bill: int
    count: int
    examples: tuple


def bounded(value):
    if value.bit_length() > 8192:
        raise OverflowError("consensus bits")
    return value


def votes(index, distance, size, work):
    """Reverse the requested coefficient. Keep labelled occurrences distinct."""
    circuit = index.circuit
    total = index.counts[distance]
    pending = defaultdict(dict)
    needed = {}
    marked = Counter()

    def push(edge, degree, weight):
        if not edge.proof:
            return
        work.charge("updates", 1)
        row = pending[edge.proof]
        j = degree-edge.shift
        if j not in row:
            work.charge("outside", 1, 2000000)
            if not work["outside"] % 2048:
                work.charge("live", 0)
        row[j] = row.get(j, 0)+weight
        require(0 < row[j] <= total)

    push(circuit.root, distance, 1)
    for p in reversed(circuit.live):
        if p not in pending:
            continue
        op, left, right, shift = circuit.proofs[p]
        layer = pending.pop(p)
        needed[p] = tuple(layer)
        for j, contexts in layer.items():
            d = j+shift
            if op == "lit":
                marked[right] += contexts*circuit._weight(left, d)
                push(left, d, contexts)
            elif op == "add":
                for edge in (left, right):
                    if circuit._weight(edge, d):
                        push(edge, d, contexts)
            else:
                for i, count, n in circuit._blocks(left, right, d, work):
                    push(left, i, contexts*n)
                    push(right, d-i, contexts*(count//n))
    require(not pending)
    require(all(marked[i]+marked[-i] == total for i in index.visible))
    freq = tuple(total if j in index.on else marked[index.signs.get(j, 0)] for j in range(size))
    return freq, needed


class Layer:
    """One electorate, even when the candidate set is split into many regions."""

    def __init__(self, index, distance, prices):
        require(type(distance) is int and distance in index.counts)
        require(all(type(p) is int and p >= 0 for p in prices))
        self.index = index
        self.distance = distance
        self.prices = tuple(prices)
        require(all(0 <= j < len(prices) for j in index.on | index.signs.keys()))
        self.total = index.counts[distance]
        self.work = Budget()
        self.freq, self.needed = votes(index, distance, len(prices), self.work)
        self.loss = Counter()
        self.cost = Counter()
        for j, sign in index.signs.items():
            self.loss[sign] += self.total-self.freq[j]
            self.loss[-sign] += self.freq[j]
            self.cost[sign] += prices[j]
        self.fixed = bounded(sum(prices[j] for j in index.on))
        self.bits = {i: 1 << j for j, i in enumerate(sorted(index.visible))}
        bounded(sum(prices))
        bounded(self.total*len(prices))

    def score(self, changes):
        h = sum(self.total-v if j in changes else v for j, v in enumerate(self.freq))
        return h, sum(self.prices[j] for j in changes)

    def search(self, cap, cutoff, tree):
        """Return the best (loss, bill) within both limits and per-leaf counters.

        Integer leaves are price slopes in 1e-10 mean loss per byte.
        Internal tuples split on one occurrence (index, absent, present).
        """
        require(type(cap) is int and cap >= 0 and type(cutoff) is int and cutoff >= 0)
        bounded(cap)
        bounded(cutoff)
        best = None
        work = []
        stack = [(tree, {})]
        while stack:
            node, pins = stack.pop()
            if type(node) is tuple:
                require(len(node) == 3)
                j, absent, present = node
                require(type(j) is int and 0 <= j < len(self.prices) and j not in pins)
                require(len(stack)+len(work) < 15)
                stack.extend([(present, pins | {j: True}), (absent, pins | {j: False})])
                continue
            require(type(node) is int and 0 < node <= 10**18)
            w = Budget()
            work.append(w)
            result = self._leaf(pins, cap-self.fixed, cutoff, node, w)
            if result is None:
                continue
            if best is None or result[:2] < best[:2]:
                best = result
            elif result[:2] == best[:2]:
                best = Winner(*best[:2], bounded(best.count+result.count),
                              (best.examples+result.examples)[:2])
        if best:
            require(0 < best.count <= self.total and best.loss <= cutoff and best.bill <= cap)
            require(len(set(best.examples)) == min(2, best.count))
            for changes in best.examples:
                require(self.score(changes) == best[:2])
                d, rank = self.index.address(changes, self.work)
                require(d == self.distance and self.index.select(d, rank, self.work) == changes)
        return best, work

    def _leaf(self, pins, cap, cutoff, slope, work):
        if cap < 0:
            return None
        index = self.index
        required = set()
        for j, present in pins.items():
            if j in index.signs:
                sign = index.signs[j]
                required.add(sign if present else -sign)
            elif present != (j in index.on):
                return None
        if any(-s in required for s in required):
            return None
        a, b = 10**10, bounded(slope*self.total)
        limit = bounded(a*cutoff+b*cap)
        bounded(a*self.total*len(self.prices)+b*sum(self.prices))
        c = index.circuit
        root = c.root.proof, self.distance-c.root.shift
        mins = {0: {0: 0}}

        def arcs(p, j):
            op, x, y, shift = c.proofs[p]
            if op == "lit":
                if -y not in required and j in mins[x.proof]:
                    yield (x.proof, j), None, y
            elif op == "add":
                for edge in (x, y):
                    k = j+shift-edge.shift
                    if k in mins[edge.proof]:
                        yield (edge.proof, k), None, 0
            else:
                start = max(0, j+1-len(c.values[y.gate]))
                stop = min(j+1, len(c.values[x.gate]))
                work.charge("pairs", stop-start)
                for k in range(start, stop):
                    if k in mins[x.proof] and j-k in mins[y.proof]:
                        yield (x.proof, k), (y.proof, j-k), 0

        def score(x, y, s):
            children = mins[x[0]][x[1]] + (mins[y[0]][y[1]] if y else 0)
            return children+a*self.loss[s]+b*self.cost[s]

        # Inside scalar minima at the exact relative degree of each proof.
        for p in c.live:
            work.charge("live", 1)
            values = mins[p] = {}
            for j in self.needed.get(p, ()):
                work.charge("states", 1, 2000000)
                low = min((score(*arc) for arc in arcs(p, j)), default=None)
                if low is not None:
                    values[j] = low
        if root[1] not in mins[root[0]]:
            return None
        slack = limit-mins[root[0]][root[1]]
        if slack < 0:
            work["strict"] = 1
            return None

        # Each parent offers its remaining slack after paying for this split.
        room = defaultdict(dict)
        room[root[0]][root[1]] = slack
        for p in reversed(c.live):
            for j, delta in room.get(p, {}).items():
                for x, y, s in arcs(p, j):
                    child = delta+mins[p][j]-score(x, y, s)
                    if child < 0:
                        continue
                    for edge in (x, y):
                        if edge:
                            row = room[edge[0]]
                            k = edge[1]
                            if k not in row:
                                work.charge("use", 1, 2000000)
                            row[k] = max(child, row.get(k, 0))

        unit = {0: (0, 1, (0,))}
        tables = {(0, 0): unit, None: unit}
        for p in c.live:
            if p not in room:
                continue
            work.charge("live", 1)
            for j, delta in room[p].items():
                ceiling = delta+mins[p][j]
                candidates = {}
                for x, y, s in arcs(p, j):
                    if score(x, y, s) > ceiling:
                        continue
                    left, right = tables[x], tables[y]
                    work.charge("products", len(left)*len(right), 2000000)
                    for u, (h, m, ls) in left.items():
                        for v, (k, t, rs) in right.items():
                            bill = u+v+self.cost[s]
                            if bill > cap:
                                break
                            loss = h+k+self.loss[s]
                            if loss > cutoff or a*loss+b*bill > ceiling:
                                continue
                            if bill not in candidates and len(candidates) >= 80000:
                                raise OverflowError("consensus bills")
                            old, count, masks = candidates.get(bill, (loss, 0, ()))
                            if loss > old:
                                continue
                            if loss < old:
                                count, masks = 0, ()
                            if len(masks) < 2:
                                add = tuple(i | l | self.bits.get(s, 0) for i in ls for l in rs)
                                masks = (masks+add)[:2]
                            candidates[bill] = loss, bounded(count+m*t), masks
                # Increasing bills, strictly decreasing losses. Keep ties at identical pairs.
                out = tables[p, j] = {}
                record = cutoff+1
                for bill in sorted(candidates):
                    if candidates[bill][0] < record:
                        work.charge("rows", 1, 250000)
                        out[bill] = candidates[bill]
                        record = out[bill][0]
        if not tables[root]:
            return None
        price = max(tables[root])
        loss, count, masks = tables[root][price]
        examples = []
        for mask in masks:
            signs = {i if bit & mask else -i for i, bit in self.bits.items()}
            require(required <= signs)
            examples.append(index._expand(signs))
        return Winner(loss, price+self.fixed, count, tuple(examples))
