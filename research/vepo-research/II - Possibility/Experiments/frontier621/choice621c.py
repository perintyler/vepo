"""Exact max-sum elimination with a best-first finish on the remaining factors."""

from collections import Counter, defaultdict

from attached_rules import TRUE
from migration_check import require
from ordinal_diagram import min_fill
from price_pruning import simplify_prices
from residual_search import Infeasible, bundle, search


IMPOSSIBLE = (0, 0)
ZERO = (1, 0)


def shift(edge, offset):
    return (edge[0], edge[1]+offset) if edge[0] else IMPOSSIBLE


class Diagram:
    """A root edge gives an additive constant and a normalized suffix."""

    def __init__(self, count, work):
        self.work = work
        self.nodes = [(count+1, IMPOSSIBLE, IMPOSSIBLE), (count+1, ZERO, ZERO)]
        self.index = {}
        self.memo = {}

    def make(self, k, lo, hi):
        if lo == hi:
            return lo
        require(1 <= k < min(self.nodes[lo[0]][0], self.nodes[hi[0]][0]))
        offset = lo[1] if lo[0] else hi[1]
        key = k, shift(lo, -offset), shift(hi, -offset)
        if key not in self.index:
            if len(self.nodes) >= 150000:
                raise OverflowError("live weighted nodes")
            self.work.charge("nodes", 1)
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key], offset

    def combine(self, a, b, maximum=False):
        """Factor out both offsets for sum, only a common offset for max."""
        if a > b:
            a, b = b, a
        i, x = a
        j, y = b
        if not i:
            return b if maximum else IMPOSSIBLE
        if maximum and i == j:
            return b
        if not maximum and i == 1:
            return shift(b, x)
        key = i, j, y-x if maximum else None
        if key not in self.memo:
            self.work.charge("calls", 1)
            k, lo, hi = self.nodes[i]
            t, left, right = self.nodes[j]
            if k > t:
                lo = hi = (i, 0)
            if t > k:
                left = right = (j, 0)
            if maximum:
                left, right = shift(left, y-x), shift(right, y-x)
            low = self.combine(lo, left, maximum)
            high = self.combine(hi, right, maximum)
            if len(self.memo) >= 400000:
                raise OverflowError("weighted combination cache")
            self.memo[key] = self.make(min(k, t), low, high)
        return shift(self.memo[key], x if maximum else x+y)

    def compact(self, buckets, archive):
        """Retain every edge needed for future costs and reverse recovery."""
        self.memo.clear()
        self.index.clear()
        needed = {t for group in buckets.values() for t, _ in group}
        for j in range(len(self.nodes)-1, 1, -1):
            if j in needed:
                _, lo, hi = self.nodes[j]
                needed.update((lo[0], hi[0]))
        self.work.charge("profile", len(self.nodes))
        self.work['forward_only']=len(needed)
        needed.update(t for t, _ in archive.values())
        for j in range(len(self.nodes)-1, 1, -1):
            if j in needed:
                _, lo, hi = self.nodes[j]
                needed.update((lo[0], hi[0]))
        mapping = {0: 0, 1: 1}

        def remap(edge):
            return mapping[edge[0]], edge[1]

        for j in range(2, len(self.nodes)):
            if j in needed:
                k, lo, hi = self.nodes[j]
                key = k, remap(lo), remap(hi)
                u = len(mapping)
                mapping[j] = u
                self.nodes[u] = key
                self.index[key] = u
        self.work.charge("compact", len(self.nodes))
        del self.nodes[len(mapping):]
        for k, edges in buckets.items():
            buckets[k] = list(map(remap, edges))
        for k, edge in archive.items():
            archive[k] = remap(edge)
        self.work["retained"] = len(self.nodes)

    def choice(self, lo, hi):
        memo = {}

        def prefer(a, b):
            i, x = a
            j, y = b
            if not i or not j or i == j:
                return (1, int(not i or (j and y >= x)))
            key = i, j, y-x
            if key in memo:
                return memo[key]
            k, s, t = self.nodes[i]
            u, l, h = self.nodes[j]
            if k > u:
                s = t = (i, 0)
            if u > k:
                l = h = (j, 0)
            first = prefer(s, shift(l,y-x))
            second = prefer(t, shift(h,y-x))
            if len(memo)>=400000:
                raise OverflowError('choice budget')
            self.work.charge("compare", 1)
            memo[key] = self.make(min(k,u), first, second)
            return memo[key]

        result = prefer(lo, hi)
        memo.clear()
        return result

    def recover(self, order, stop, archive, x):
        def evaluate(edge):
            t, score = edge
            while t >= 2:
                self.work.charge("walk", 1)
                k, lo, hi = self.nodes[t]
                t, a = hi if x[order[k-1]] else lo
                score += a
            return t, score

        for i in range(stop-1, 0, -1):
            feasible, score = evaluate(archive.get(i, (1,1)))
            require(feasible and score in (0,1))
            x[order[i-1]] = bool(score)


def layout(variables, rows, work):
    graph = {i: set() for i in variables}
    frequency = Counter()
    for row in rows:
        scope = set(map(abs, row)) - {TRUE}
        frequency.update(map(abs, row))
        for t in scope:
            graph[t].update(scope - {t})
    order, widths = min_fill(graph, work)
    work["width"] = max(widths, default=0)
    # Leave width + 1 variables. Branch on frequent switches early in that suffix.
    stop = max(1, len(order)-work["width"])
    order[stop-1:] = sorted(order[stop-1:], key=lambda t: (-frequency[t], t))
    return order, stop


def optimize(variables, clauses, pairs, weights, work):
    """Maximize a signed integer sum of conjunctions. Return one physical model."""
    require(len(pairs) == len(weights) and all(type(w) is int for w in weights))
    require(all(type(t) is int and 0 < t < TRUE for t in variables))
    require(all(len(pair) == 2 for pair in pairs))
    for row in list(clauses) + list(pairs):
        require(all(type(t) is int and (abs(t) == TRUE or abs(t) in variables) for t in row))
    hard, terms = simplify_prices(clauses, pairs, work)
    order, stop = layout(variables, hard + terms, work)
    ranks = {t: i+1 for i, t in enumerate(order)}
    diagram = Diagram(len(order), work)
    buckets = defaultdict(list)
    archive = {}

    def store(edge):
        if not edge[0]:
            raise Infeasible()
        buckets[diagram.nodes[edge[0]][0]].append(edge)

    for row in hard:
        if TRUE in row or any(-t in row for t in row):
            continue
        edge = IMPOSSIBLE
        for t in sorted(set(row) - {-TRUE}, key=lambda t: -ranks[abs(t)]):
            lo, hi = (edge, ZERO) if t > 0 else (ZERO, edge)
            edge = diagram.make(ranks[abs(t)], lo, hi)
        store(edge)
    for row, weight in zip(terms, weights, strict=True):
        if not weight or -TRUE in row or any(-t in row for t in row):
            continue
        edge = (1, weight)
        for t in sorted(set(row) - {TRUE}, key=lambda t: -ranks[abs(t)]):
            lo, hi = (ZERO, edge) if t > 0 else (edge, ZERO)
            edge = diagram.make(ranks[abs(t)], lo, hi)
        store(edge)

    for i in range(1, stop):
        if i not in buckets:
            continue
        if len(diagram.nodes) > max(55000, work["retained"]+15000):
            diagram.compact(buckets, archive)
        joint = ZERO
        for edge in buckets.pop(i):
            joint = diagram.combine(joint, edge)
            if len(diagram.memo) > 150000:
                diagram.memo.clear()
        k, lo, hi = diagram.nodes[joint[0]]
        if k == i:
            archive[i] = diagram.choice(lo,hi)
        store(shift(diagram.combine(lo, hi, maximum=True), joint[1]) if k == i else joint)

    diagram.compact(buckets, archive)
    edges = bundle(diagram, [e for group in buckets.values() for e in group], stop)
    remaining = {0: edges}
    diagram.compact(remaining, archive)
    edges = remaining[0]
    best, x = search(diagram.nodes, edges, order, stop, work)
    diagram.recover(order, stop, archive, x)

    def sign(t):
        return (abs(t) == TRUE or x[abs(t)]) == (t > 0)

    require(all(any(sign(t) for t in row) for row in clauses))
    require(best == sum(a for row, a in zip(pairs, weights, strict=True)
                        if all(sign(t) for t in row)))
    return best, x

