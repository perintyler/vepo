"""Bound additive prices at a prescribed minimum distance using active lines."""

from collections import Counter
from functools import cache

from effect_consensus import bounded
from migration_check import require


def maximize(radius, evaluate, work):
    """Maximize a lower envelope on integers. Each call supplies one active line."""
    best = left = right = None
    price = probes = 0
    while True:
        value, slope, data = evaluate(price)
        probes += 1
        if best is None or value > best[0]:
            best = value, price, data
        if not slope:
            break
        line = price, slope, value-slope*price
        if slope > 0:
            left = line
            if price == radius:
                break
        else:
            right = line
            if price == -radius:
                break
        if left is None or right is None:
            price = radius if left else -radius
            continue

        lo, a, u = left
        hi, b, v = right
        if lo+1 >= hi:
            break
        # The lower of these two lines bounds the objective from above.
        num, den = v-u, a-b
        require(lo*den <= num <= hi*den)
        h = num//den
        if max(min(a*i+u, b*i+v) for i in (h, h+1)) <= best[0]:
            work["cert"] += 1
            break
        if probes >= 16:
            work["bisect"] += 1
            price = (lo+hi)//2
        else:
            price = max(lo+1, min(hi-1, (2*num+den)//(2*den)))
    work["longest"] = max(work["longest"], probes)
    return best


def reachable(index, work):
    live, uses = set(), Counter()
    todo = [index.root.proof]
    while todo:
        p = todo.pop()
        if not p or p in live:
            continue
        work.charge("live", 1, 200000)
        live.add(p)
        op, x, y = index.nodes[p]
        if op != "power":
            for edge in (x, y):
                todo.append(edge.proof)
                uses[edge.proof] += 1
    return sorted(live), uses


class Relaxation:
    """Fix score P*k + Q*b, then price physical degrees independently."""

    def __init__(self, index, distance, bills, work, p, q, graph):
        self.index, self.distance, self.work = index, distance, work
        self.p, self.q = p, q
        self.order, self.uses = graph
        self.weights = weights = [p+q*v for v in bills]
        radius = bounded(sum(map(abs, weights))+1)
        count, value = len(index.on), sum(weights[j] for j in index.on)
        sizes, costs = Counter(), Counter()
        for j, sign in index.signs.items():
            if sign < 0:
                count += 1
                value += weights[j]
            sizes[abs(sign)] += 1 if sign > 0 else -1
            costs[abs(sign)] += weights[j] if sign > 0 else -weights[j]

        @cache
        def cost(mask):
            work.charge("labels", mask.bit_count())
            k = score = 0
            while mask:
                bit = mask & -mask
                mask -= bit
                key = index.names[bit.bit_length()-1]
                k += sizes[key]
                score += costs[key]
            return k, score

        self.cost = cost
        k, score = cost(index.root.bits)
        self.offset = count+k, value+score
        self.lower, self.price, self.inside = maximize(radius, self.evaluate, work)

    def evaluate(self, price):
        """Return a lower bound, its active slope and the local minima."""
        self.work.charge("search", 1, 5000)
        self.work.charge("nodescan", len(self.order))
        table = {0: (0, 0)}

        def edge_cost(edge):
            score, degree = table[edge.proof]
            return score+self.cost(edge.bits)[1]-price*edge.shift, degree+edge.shift

        for p in self.order:
            op, x, y = self.index.nodes[p]
            if op == "power":
                self.work.charge("term", len(x))
                score = degree = 0
                for a, b in x:
                    value, step = min((self.cost(a)[1], 0), (self.cost(b)[1]-price*y, y))
                    score += value
                    degree += step
                table[p] = score, degree
            elif op == "add":
                table[p] = min(edge_cost(x), edge_cost(y))
            else:
                left, right = table[x.proof], table[y.proof]
                table[p] = left[0]+right[0], left[1]+right[1]
        root = self.index.root
        score, degree = table[root.proof]
        bound = score+self.offset[1]+price*(self.distance-root.shift)
        return bound, self.distance-degree-root.shift, table

    def allowances(self, slack):
        """Any parent may use a shared proof. Retain the most generous offer."""
        offers = {self.index.root.proof: slack}
        for p in reversed(self.order):
            if p not in offers:
                continue
            op, x, y = self.index.nodes[p]
            if op == "power":
                continue
            for edge in (x, y):
                extra = 0
                if op == "add":
                    extra = (self.inside[edge.proof][0]+self.cost(edge.bits)[1]
                             - self.price*edge.shift-self.inside[p][0])
                    require(extra >= 0)
                offer = offers[p]-extra
                if offer > offers.get(edge.proof, -1):
                    offers[edge.proof] = offer
        return offers
