"""Reprice a compiled repair family, count distinct ties and recover endpoint witnesses."""

from collections import Counter

from image_front import ImageFront, signed
from lift_front import ZERO, add
from migration_check import require
from order_blocks import Work
from repair_rules import labels


def subtract(a, b):
    return tuple(i-j for i, j in zip(a, b, strict=True))


class EffectPrices:
    """Keep already charged paths only while another change could touch them."""

    def __init__(self, family, chunks, weights=None, prepaid=(), protected=()):
        require(family.schema == tuple((path, tuple(q)) for path, q, _ in chunks))
        items = tuple(protected)
        require(all(type(i) is int and 0 <= i < len(chunks) for i in items))
        self.protected = frozenset(items)
        self.diagram = family.diagram
        self.weights = list(weights) if weights is not None else [n for _, _, n in chunks]
        require(len(self.weights) == len(chunks))
        require(all(type(n) is int and n > 0 for n in self.weights))
        self.work = Work()
        bits = {p: 1 << i for i, p in enumerate(sorted({p for p, _, _ in chunks}))}
        paid = set(prepaid)
        require(paid <= bits.keys())
        self.bit = [bits[p] for p, _, _ in chunks]
        self.live = {0: 0, 1: 0}
        # Edges only point to earlier nodes.
        for node in sorted(self.diagram.reachable(family.root)):
            j, low, high = self.diagram.nodes[node]
            self.live[node] = self.bit[j] | self.live[low[0]] | self.live[high[0]]
        self.root = family.root[0], sum(bits[p] for p in paid) & self.live[family.root[0]]
        self.extra = (0, 0, family.root[1])
        self.memo = {}
        self.counts = {add(c, self.extra): n for c, n in self._solve(self.root).items()}

    def _arcs(self, key):
        node, paid = key
        j, low, high = self.diagram.nodes[node]
        bit = self.bit[j]
        if low[0]:
            yield None, (low[0], paid & self.live[low[0]]), (0, 0, low[1])
        if j in self.protected:
            return
        cost = int(not (paid & bit)), self.weights[j], high[1]
        yield j, (high[0], (paid | bit) & self.live[high[0]]), cost

    def _solve(self, key, depth=0):
        if depth > 400:
            raise OverflowError("price depth")
        if key[0] == 0:
            return {}
        if key[0] == 1:
            return {ZERO: 1}
        if key not in self.memo:
            self.work.charge("states", 1, 150000)
            prices = Counter()
            for _, target, fee in self._arcs(key):
                tails = self._solve(target, depth+1)
                self.work.charge("extensions", len(tails), 2000000)
                for c, n in tails.items():
                    prices[add(c, fee)] += n
            self.work.charge("pareto", len(prices)**2)
            self.memo[key] = {
                c: n for c, n in prices.items()
                if not any(t != c and all(x <= y for x, y in zip(t, c)) for t in prices)
            }
        return self.memo[key]

    def _blocks(self, key, cost):
        for j, target, fee in self._arcs(key):
            remaining = subtract(cost, fee)
            n = self._solve(target).get(remaining, 0)
            if n:
                yield j, target, remaining, n

    def select(self, cost, rank):
        require(type(rank) is int and 0 <= rank < self.counts.get(cost, 0))
        key, remaining = self.root, subtract(cost, self.extra)
        changes = set()
        while key[0] != 1:
            for j, target, rest, count in self._blocks(key, remaining):
                if rank >= count:
                    rank -= count
                    continue
                if j is not None:
                    changes.add(j)
                key, remaining = target, rest
                break
            else:
                raise ValueError("empty price block")
        require(rank == 0 and remaining == ZERO)
        return frozenset(changes)

    def rank(self, cost, changes):
        require(cost in self.counts)
        key, remaining = self.root, subtract(cost, self.extra)
        rank = 0
        pending = set(changes)
        while key[0] != 1:
            i = self.diagram.nodes[key[0]][0]
            for j, target, rest, count in self._blocks(key, remaining):
                if (j is not None) != (i in pending):
                    rank += count
                    continue
                pending.discard(i)
                key, remaining = target, rest
                break
            else:
                raise ValueError("outside frontier")
        require(not pending and remaining == ZERO)
        return rank


def witness(model, base, final, callers, chunks, changes, physical):
    """Pin the visible target. Recover one physical pair with its original byte bill."""
    observations = {i: q for i, (_, q, _) in enumerate(chunks)}
    pin = signed(observations, labels(model, observations) ^ changes)
    direct = ImageFront(model, base, set(final) | pin, callers, chunks)
    actual = (len({chunks[i][0] for i in changes}), sum(chunks[i][2] for i in changes), physical)
    require(set(direct.plans) == {actual})
    delta, old, new = direct.witness(actual)
    require(changes == delta)
    return actual, old, new, direct.work
