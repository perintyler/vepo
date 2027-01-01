"""Optimize one shared polarity per file for the resident score updates.

Cost in bytes for each active nonempty product of degree d is 3 + 2*d,
plus 4 for each nonzero attached coefficient. Coefficients are integers.
"""

from collections import Counter, defaultdict
from functools import reduce
import json
from operator import or_

from spelling_cost import Work, bits, subsets
from spelling_files import expanded, pinned
from spelling_source import require

# Search origin only. All 121 active coordinates remain free.
START = 611001561649754259943607527477834775100791199


def sizes(scores):
    active = Counter(m for row in scores for m, v in row.items() if m and v)
    links = sum(m.bit_count() for m in active)
    attached = sum(active.values())
    return 3 * len(active) + 2 * links + 4 * attached, len(active), links, attached


def width_floors(scores, work):
    """Maximal supports retain their absolute coefficient under every flip."""
    mandatory = {}
    for j, row in enumerate(scores):
        kept = []
        for mask in sorted(row, key=lambda k: -k.bit_count()):
            if not mask or not row[mask]:
                continue
            work.charge("maximal", len(kept))
            if not any(m & mask == mask for m in kept):
                kept.append(mask)
                mandatory[j, mask] = abs(row[mask])
    supports = {m for j, m in mandatory}
    return {
        "product": len(supports) - 1,
        "fan": len(mandatory),
        "updates": sum(m.bit_count() for m in supports),
        "owner": max((j for j, m in mandatory), default=0),
        "change": 2 * max(mandatory.values(), default=0),
    }


class Fees:
    """Shared ordered decision diagrams for coefficient and product presence."""

    def __init__(self, work):
        self.work = work
        self.nodes = [None, None]  # false and true
        self.index = {}
        self.unions = {}
        self.implications = {}
        self.signs = {0: (0, 0), 1: (0, 0)}

    def node(self, bit, low, high):
        if low == high:
            return low
        key = bit, low, high
        if key not in self.index:
            self.work.charge("records", 1, 400_000)
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def nonzero(self, row):
        """Classify signs by interval bounds, splitting only if zero is possible."""
        self.work.charge("signed", 1 + len(row))
        if not row:
            return 0
        c = row.get(0, 0)
        if (c + sum(v for m, v in row.items() if m and v < 0) > 0 or
                c + sum(v for m, v in row.items() if m and v > 0) < 0):
            return 1
        scope = reduce(or_, row, 0)
        bit = scope & -scope
        require(bit)
        low = {m: v for m, v in row.items() if not m & bit}
        high = low.copy()
        for m, v in row.items():
            if m & bit:
                high[m ^ bit] = high.get(m ^ bit, 0) + v
        return self.node(bit, self.nonzero(low),
                         self.nonzero({m: v for m, v in high.items() if v}))

    def aligned(self, a, b):
        i, u, v = self.nodes[a]
        j, p, q = self.nodes[b]
        if i > j:
            u = v = a
        if j > i:
            p = q = b
        return min(i, j), u, v, p, q

    def either(self, a, b):
        if a == b or not b:
            return a
        if not a or b == 1:
            return b
        if a == 1:
            return a
        key = min(a, b), max(a, b)
        if key not in self.unions:
            self.work.charge("records", 1, 400_000)
            k, u, v, p, q = self.aligned(a, b)
            self.unions[key] = self.node(k, self.either(u, p), self.either(v, q))
        return self.unions[key]

    def charges(self, scores):
        # A term t contributes to each m inside it when all bits t-m flip.
        # The common sign depending on flips in m cannot affect presence.
        groups = defaultdict(lambda: defaultdict(dict))
        for j, row in enumerate(scores):
            for t, v in row.items():
                if not t or not v:
                    continue
                require(t > 0 and type(v) is int)
                self.work.charge("incidences", (1 << t.bit_count()) - 1, 2_000_000)
                for m in subsets(t):
                    if m:
                        groups[m][j][t ^ m] = v
        fees = Counter()
        for m, outputs in groups.items():
            roots = [self.nonzero(row) for row in outputs.values()]
            for q in roots:
                fees[q] += 4
            fees[reduce(self.either, roots)] += 3 + 2 * m.bit_count()
        fees.pop(0, None)
        return fees

    def truth(self, q, mask):
        while q > 1:
            bit, lo, hi = self.nodes[q]
            q = hi if mask & bit else lo
        return q

    def value(self, fees, mask):
        self.work.charge("evaluate", len(fees))
        return sum(w * self.truth(q, mask) for q, w in fees.items())

    def implies(self, a, b):
        if a == b or a == 0 or b == 1:
            return True
        if a == 1 or b == 0:
            return False
        if (a, b) not in self.implications:
            self.work.charge("records", 1, 400_000)
            _, u, v, p, q = self.aligned(a, b)
            self.implications[a, b] = self.implies(u, p) and self.implies(v, q)
        return self.implications[a, b]

    def influence(self, q):
        """Variables that can increase and decrease a predicate, respectively."""
        if q not in self.signs:
            bit, a, b = self.nodes[q]
            u, v = self.influence(a)
            p, r = self.influence(b)
            self.signs[q] = (u | p | (0 if self.implies(b, a) else bit),
                             v | r | (0 if self.implies(a, b) else bit))
        return self.signs[q]

    def scope(self, q):
        inc, dec = self.influence(q)
        return inc | dec

    def restrict(self, fees, fixed, ones):
        memo = {0: 0, 1: 1}

        def visit(q):
            if q in memo:
                return memo[q]
            self.work.charge("restrict", 1)
            bit, lo, hi = self.nodes[q]
            if not self.scope(q) & fixed:
                result = q
            elif bit & fixed:
                result = visit(hi if bit & ones else lo)
            else:
                result = self.node(bit, visit(lo), visit(hi))
            memo[q] = result
            return result

        out = Counter()
        for q, w in fees.items():
            out[visit(q)] += w
        out.pop(0, None)
        return out

    def preferences(self, fees):
        # Only unary predicates guarantee a strictly signed contribution.
        inc, dec, unary = Counter(), Counter(), Counter()
        for q, w in fees.items():
            up, down = self.influence(q)
            self.work.charge("influence", up.bit_count() + down.bit_count())
            for k in bits(up):
                inc[k] += w
            for k in bits(down):
                dec[k] += w
            if (up | down).bit_count() == 1:
                unary[up | down] += w if up else -w
        fixed = ones = 0
        for k in inc.keys() | dec.keys():
            if dec[k] <= max(unary[k], 0):
                fixed |= k
            elif inc[k] <= max(-unary[k], 0):
                fixed |= k
                ones |= k
        return fixed, ones

    def nonnegative(self, delta, depth):
        self.work.charge("bounds", len(delta))
        if delta.get(1, 0) + sum(w for q, w in delta.items() if q > 1 and w < 0) >= 0:
            return True
        if not depth or self.value(delta, 0) < 0:
            return False
        weights = Counter()
        for q, v in delta.items():
            if q > 1 and v:
                scope = self.scope(q)
                self.work.charge("votes", scope.bit_count())
                for bit in bits(scope):
                    weights[bit] += abs(v)
        k = max(weights, key=weights.get)
        return all(self.nonnegative(self.restrict(delta, k, x), depth - 1)
                   for x in (0, k))

    def differences(self, fees, depth):
        fixed = ones = 0
        for k in bits(reduce(or_, map(self.scope, fees), 0)):
            # Counter subtraction by operator would discard negative weights.
            row = self.restrict(fees, k, k)
            row.subtract(self.restrict(fees, k, 0))
            delta = {q: w for q, w in row.items() if w}
            if self.nonnegative(delta, depth):
                fixed |= k
            elif self.nonnegative({q: -w for q, w in delta.items()}, depth):
                fixed |= k
                ones |= k
        return fixed, ones

    def minimum(self, fees):
        ones = 0
        for depth in range(5):
            while True:
                active = fees.copy()
                active.pop(1, None)
                if not active:
                    return fees.get(1, 0), ones
                fixed, high = self.preferences(active)
                if not fixed:
                    fixed, high = self.differences(active, depth)
                if not fixed:
                    break
                ones |= high
                fees = self.restrict(fees, fixed, high)

        terms = {}
        for q, w in fees.items():
            scope = self.scope(q)
            self.work.charge("local", 1 << scope.bit_count(), 400_000)
            row = {x: w * self.truth(q, x) for x in subsets(scope)}
            transform(row, scope, -1, self.work)
            accumulate(terms, row)
        value, extra = eliminate(terms, self.work)
        return value, ones | extra


def transform(row, scope, sign, work):
    """Subset sums at +1, inversion at -1."""
    for bit in bits(scope):
        work.charge("transform", len(row) // 2)
        for x in subsets(scope ^ bit):
            row[x | bit] += sign * row[x]


def accumulate(terms, row):
    for m, v in row.items():
        if v:
            terms[m] = terms.get(m, 0) + v
            if not terms[m]:
                del terms[m]


def eliminate(terms, work):
    """Consume a storage polynomial. Remove x from G+xH by adding min(0,H)."""
    history = []
    while True:
        adj = Counter()
        for m in terms:
            work.charge("order", m.bit_count())
            for bit in bits(m):
                adj[bit] |= m
        if not adj:
            break
        k = min(adj, key=lambda b: (adj[b].bit_count(), b))
        scope = adj[k] ^ k
        work["bag"] = max(work["bag"], scope.bit_count() + 1)
        work.charge("elimination", 1 << scope.bit_count(), 400_000)
        row = {x: terms.pop(x | k, 0) for x in subsets(scope)}
        transform(row, scope, 1, work)
        history.append((k, scope, {x for x, v in row.items() if v < 0}))
        for x in row:
            row[x] = min(0, row[x])
        transform(row, scope, -1, work)
        accumulate(terms, row)
    mask = 0
    for k, scope, choose in reversed(history):
        if mask & scope in choose:
            mask |= k
    return terms.get(0, 0), mask


def optimize(models, menus, work, start=0):
    """Return an orientation and its proof statistics, or abort on limits."""
    seed = list(expanded(models, menus, start, work))
    diagram = Fees(work)
    charges = diagram.charges(seed)
    minimum, flips = diagram.minimum(charges)
    require(diagram.value(charges, flips) == minimum)
    origin = start ^ flips
    # Independent witness check by reindexing the original class tables.
    solution = list(expanded(models, menus, origin, work))
    cost, products, links, attachments = sizes(solution)
    require(cost == minimum)
    return dict(origin=origin, minimum=minimum, products=products, links=links,
                attachments=attachments, width_floors=width_floors(solution, work))


def main():
    work = Work()
    flags, _, _, _, models, menus = pinned(work)
    result = optimize(models, menus, work, START)
    print(json.dumps(dict(files=len(flags), lengths=len(models),
                          positions=sum(map(len, menus.values())),
                          entries=sum(models[n].prices[j] for n in menus for j in menus[n]),
                          layout=result, work=work), sort_keys=True))


if __name__ == "__main__":
    main()
