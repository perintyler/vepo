"""Degree-conditioned votes and signed additive optimization on a factored spectrum."""

from collections import Counter, defaultdict
from math import comb
from typing import NamedTuple

from effect_consensus import bounded
from effect_spectrum import Budget
from migration_check import require


class Optimum(NamedTuple):
    cost: int
    count: int
    changes: frozenset


def best(old, cost, count, mask):
    if old is None or cost < old[0]:
        return cost, bounded(count), mask
    if cost == old[0]:
        return cost, bounded(old[1]+count), old[2]
    return old


def choose(labels, step, degrees, price, work):
    """Within a fixed cardinality, ties can vary only at the cutoff."""
    items = []
    value = mask = 0
    for low, high in labels:
        start = price(low)
        value += start
        mask |= low
        items.append((price(high)-start, low, high))
    work.charge("prices", len(items)*len(items).bit_length())
    if not step:
        count = 1
        for delta, low, high in items:
            if delta < 0:
                mask ^= low | high
                value += delta
            elif delta == 0:
                count = bounded(count*2)
        return {0: (value, count, mask)}
    items.sort()
    answers = {0: (value, 1, mask)}
    i = 0
    while i < len(items):
        j = i+1
        while j < len(items) and items[j][0] == items[i][0]:
            j += 1
        count = 1
        for k in range(i, j):
            delta, low, high = items[k]
            value += delta
            mask ^= low | high
            count = bounded(count*(j-k)//(k+1-i))
            answers[(k+1)*step] = value, count, mask
        i = j
    return {d: answers[d] for d in degrees}


class Slice:
    """Keep the demand sets and marginals for repeated price queries at one degree."""

    def __init__(self, index, distance):
        require(type(distance) is int and distance in index.counts)
        self.index = index
        self.distance = distance
        self.total = index.counts[distance]
        self.work = Budget()
        self.needed = {}
        self.frequency = self._differentiate()

    def _differentiate(self):
        index, work = self.index, self.work
        circuit = index.circuit
        pending = defaultdict(dict)
        offsets = Counter()

        def push(edge, degree, contexts):
            if edge.bits:
                work.charge("edge", 1)
                offsets[edge.bits] += contexts*circuit._weight(edge, degree)
            if edge.proof:
                work.charge("updates", 1)
                row = pending[edge.proof]
                k = degree-edge.shift
                if k not in row:
                    work.charge("outside", 1, 2000000)
                row[k] = bounded(row.get(k, 0)+contexts)

        push(index.root, self.distance, 1)
        for p in range(len(index.nodes)-1, 0, -1):
            if p not in pending:
                continue
            work.charge("live", 1)
            op, x, y = index.nodes[p]
            layer = pending.pop(p)
            self.needed[p] = tuple(layer)
            if op == "power":
                # The same outside weight applies to every factor, with its own labels.
                step, k = y, len(x)
                low = high = 0
                work.charge("power_terms", len(layer))
                if step == 0:
                    high = low = bounded(layer[0] << (k-1))
                else:
                    for j, count in layer.items():
                        require(j % step == 0)
                        r = j//step
                        weight = comb(k, r)
                        low += count*(weight*(k-r)//k)
                        high += count*(weight*r//k)
                work.charge("broadcast", k)
                for a, b in x:
                    offsets[a] += low
                    offsets[b] += high
                continue
            for j, count in layer.items():
                if op == "add":
                    for edge in (x, y):
                        if circuit._weight(edge, j):
                            push(edge, j, count)
                else:
                    for k, mass, right in circuit._blocks(x, y, j, work):
                        push(x, k, count*right)
                        push(y, j-k, count*(mass//right))
        require(not pending)
        freq = Counter()
        for mask, count in offsets.items():
            work.charge("fan", mask.bit_count())
            while mask:
                bit = mask & -mask
                freq[index.names[bit.bit_length()-1]] += count
                mask -= bit
        for i in index.names:
            require(0 <= freq[i] <= self.total)
            freq[-i] = self.total-freq[i]
        return tuple(self.total if j in index.on else freq[index.signs.get(j, 0)]
                     for j in range(index.size))

    def minimize(self, weights, work):
        """Return the minimum, its visible multiplicity and one visible witness."""
        index = self.index
        require(len(weights) == index.size and all(type(w) is int for w in weights))
        bounded(sum(map(abs, weights)))
        constant = sum(weights[j] for j in index.on)
        slope = Counter()
        for j, sign in index.signs.items():
            if sign > 0:
                slope[sign] += weights[j]
            else:
                constant += weights[j]
                slope[-sign] -= weights[j]

        def price(mask):
            work.charge("labels", mask.bit_count())
            value = 0
            while mask:
                bit = mask & -mask
                value += slope[index.names[bit.bit_length()-1]]
                mask -= bit
            return value

        uses = Counter(e.proof for p in self.needed if index.nodes[p][0] != "power"
                       for e in index.nodes[p][1:])
        tables = {0: {0: (0, 1, 0)}}
        for p in sorted(self.needed):
            work.charge("live", 1)
            op, x, y = index.nodes[p]
            degrees = self.needed[p]
            work.charge("states", len(degrees), 2000000)
            if op == "power":
                tables[p] = choose(x, y, degrees, price, work)
                continue
            row = tables[p] = {}
            if op == "add":
                for edge in (x, y):
                    offset = price(edge.bits)
                    child = tables.get(edge.proof, {})
                    for j in degrees:
                        if j-edge.shift in child:
                            value, count, mask = child[j-edge.shift]
                            row[j] = best(row.get(j), value+offset, count, mask | edge.bits)
            else:
                left, right = tables[x.proof], tables[y.proof]
                require(not x.bits and not y.bits and x.shift == y.shift == 0)
                for j in degrees:
                    chosen = None
                    for k, _, _ in index.circuit._blocks(x, y, j, work):
                        a, m, u = left[k]
                        b, n, v = right[j-k]
                        if chosen is None or a+b <= chosen[0]:
                            chosen = best(chosen, a+b, m*n, u | v)
                    require(chosen is not None)
                    row[j] = chosen
            for edge in (x, y):
                uses[edge.proof] -= 1
                if edge.proof and not uses[edge.proof]:
                    tables.pop(edge.proof, None)
        root = index.root
        value, count, mask = tables[root.proof][self.distance-root.shift]
        changes = index.expand(mask | root.bits)
        actual = sum(weights[j] for j in changes)
        require(actual == constant+price(root.bits)+value and 0 < count <= self.total)
        return Optimum(actual, count, changes)
