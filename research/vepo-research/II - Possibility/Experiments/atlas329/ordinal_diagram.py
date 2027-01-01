'Exact integer edge-weighted diagrams for nonnegative clause elimination.'

from collections import defaultdict
from heapq import heappop, heappush
from itertools import combinations
from math import gcd

from migration_check import require


def min_fill(G, w):
    """Use number of absent neighbor pairs, degree, then integer ID."""
    G = {v: set(row) for v, row in G.items()}
    heap = []
    rank = {}

    def add(v):
        N = G[v]
        d = len(N)
        w.charge('rank', d)
        score = d * (d - 1) - sum((len(G[i] & N) for i in N))
        entry = (score, d, v)
        rank[v] = entry
        heappush(heap, entry)
        w.charge('updates', 1, 1000000)
    for v in G:
        add(v)
    order = []
    width = []
    while G:
        while True:
            z = heappop(heap)
            v = z[2]
            if z == rank.get(v):
                break
        del rank[v]
        N = G.pop(v)
        order.append(v)
        width.append(len(N))
        affected = set(N)
        w.charge('pairs', len(N) ** 2)
        for i, j in combinations(sorted(N), 2):
            if i not in G[j]:
                affected.update(G[i] & G[j])
                G[i].add(j)
                G[j].add(i)
                w.charge('edges', 2, 1000000)
        for i in N:
            G[i].remove(v)
        for i in affected - {v}:
            add(i)
    return (order, width)


ONE = (1, 0)
ZERO = (0, 0)


def scale(k, z):
    u = k * z[0]
    if u.bit_length() > 8192:
        raise OverflowError('bits')
    return (u, z[1]) if u else ZERO


def common(a, b):
    d = gcd(a, b)
    return -d if (a or b) < 0 else d


class Diagram:
    """A node selects two scaled child functions. Node zero denotes one."""

    def __init__(self, w):
        self.nodes = [(10 ** 6, None, None)]
        self.unique = {}
        self.memo = {}
        self.w = w

    def mk(self, v, a, b):
        if a == b:
            return a
        d = common(a[0], b[0])
        key = (v, (a[0] // d, a[1]), (b[0] // d, b[1]))
        j = self.unique.get(key)
        if j is None:
            j = len(self.nodes)
            if j > 200000:
                raise OverflowError('live')
            self.w.charge('nodes', 1, 2000000)
            self.w['peak'] = max(self.w['peak'], j)
            self.unique[key] = j
            self.nodes.append(key)
        return (d, j)

    def branch(self, a, v, side):
        k, i = a
        top, lo, hi = self.nodes[i]
        return scale(k, hi if side else lo) if v == top else a

    def apply(self, mul, a, b, depth=0):
        if depth > 200:
            raise OverflowError('depth')
        self.w.charge('apply', 1)
        if a[1] > b[1]:
            a, b = (b, a)
        (x, i), (y, j) = (a, b)
        if mul:
            if not i:
                return scale(x, b)
            d = x * y
            key = (i, j)
            a, b = ((1, i), (1, j))
        else:
            if not x:
                return b
            if not y:
                return a
            if i == j:
                return scale(x + y, (1, i))
            d = common(x, y)
            a, b = ((x // d, i), (y // d, j))
            key = (i, j, a[0], b[0])
        if key in self.memo:
            return scale(d, self.memo[key])
        v = min(self.nodes[i][0], self.nodes[j][0])
        lo = self.apply(mul, self.branch(a, v, 0), self.branch(b, v, 0), depth + 1)
        hi = self.apply(mul, self.branch(a, v, 1), self.branch(b, v, 1), depth + 1)
        z = self.mk(v, lo, hi)
        if len(self.memo) >= 400000:
            raise OverflowError('memo')
        self.memo[key] = z
        return scale(d, z)

    def remove(self, a, v, depth=0):
        if depth > 200:
            raise OverflowError('depth')
        self.w.charge('remove', 1)
        x, i = a
        t, lo, hi = self.nodes[i]
        if t > v:
            return scale(2, a)
        # Key lengths distinguish sum-out, multiplication and addition.
        key = (v, i, 0)
        if key not in self.memo:
            if t == v:
                z = self.apply(False, lo, hi)
            else:
                z = self.mk(t, self.remove(lo, v, depth + 1), self.remove(hi, v, depth + 1))
            if len(self.memo) >= 400000:
                raise OverflowError('memo')
            self.memo[key] = z
        return scale(x, self.memo[key])

    def collect(self, pool):
        """Remap live roots including the archive. Drop temporary memo keys."""
        self.memo.clear()
        self.unique.clear()
        old = self.nodes
        self.nodes = [old[0]]
        remap = {0: 0}

        def visit(z, depth=0):
            if depth > 200:
                raise OverflowError('depth')
            d, i = z
            if i not in remap:
                v, a, b = old[i]
                key = (v, visit(a, depth + 1), visit(b, depth + 1))
                remap[i] = self.unique[key] = len(self.nodes)
                self.nodes.append(key)
            return (d, remap[i])
        for p, batch in pool.items():
            pool[p] = [(scope, visit(z)) for scope, z in batch]
        self.w.charge('kept', len(remap))
        del visit


def compile_index(V, C, order, w):
    """Archive each bucket product before eliminating its first variable."""
    rank = {i: k for k, i in enumerate(order)}
    require(len(rank) == len(order) == len(V) and set(rank) == V)
    require(len(order) < 10 ** 6)
    f = Diagram(w)
    pool = defaultdict(list)
    for c in C:
        require(c and len({abs(x) for x in c}) == len(c))
        z = ZERO
        for x in sorted(c, key=lambda i: -rank[abs(i)]):
            v = rank[abs(x)]
            z = f.mk(v, z, ONE) if x > 0 else f.mk(v, ONE, z)
        scope = frozenset((abs(i) for i in c))
        pool[min(scope, key=rank.get)].append((scope, z))
    total = 1
    nextgc = 65000
    for j, v in enumerate(order):
        w['step'] = j
        batch = pool.pop(v, [])
        value = ONE
        scope = set()
        for s, z in sorted(batch, key=lambda p: len(p[0])):
            value = f.apply(True, value, z)
            scope.update(s)
        pool[None].append((v, value))
        scope.discard(v)
        value = f.remove(value, j)
        if scope:
            pool[min(scope, key=rank.get)].append((frozenset(scope), value))
        else:
            require(value[1] == 0)
            total *= value[0]
        if len(f.nodes) > nextgc or len(f.memo) > 120000:
            f.collect(pool)
            nextgc = min(199000, len(f.nodes) + 65000)
    f.collect(pool)
    w['index'] = len(f.nodes)
    archive = pool.pop(None, [])
    require(not pool and total >= 0)
    f.unique.clear()
    return (total, archive, f)


def address(index, k, w, model=None):
    """Decode a local rank, or compute it when a model is supplied."""
    N, A, f = index
    require(N > 0)
    if model is None:
        require(type(k) is int and 0 <= k < N)
    else:
        k = 0
    bits = [None] * len(A)

    def evaluate(edge):
        x, i = edge
        while i:
            w.charge('hops', 1)
            j, a, b = f.nodes[i]
            require(bits[j] is not None)
            m, i = b if bits[j] else a
            x *= m
        return x
    values = {}
    for j in reversed(range(len(A))):
        v, z = A[j]
        bits[j] = False
        a = evaluate(z)
        bits[j] = True
        b = evaluate(z)
        require(min(a, b) >= 0 and a + b)
        # Other factors give the same multiplier for both branches.
        left, r = divmod(N * a, a + b)
        require(not r)
        bit = k >= left if model is None else model[v]
        require(type(bit) is bool)
        if bit:
            k += -left if model is None else left
            N -= left
        else:
            N = left
        require(N > 0)
        values[v] = bits[j] = bit
        w.charge('splits', 1)
    require(N == 1)
    if model is None:
        require(k == 0)
        return values
    return k
