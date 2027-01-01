'Exact integer edge-weighted diagrams for nonnegative clause elimination.'

from collections import defaultdict
from heapq import heappop, heappush
from itertools import combinations
from math import gcd

from migration_check import require


def min_fill(G, w, hidden):
    """Use number of absent neighbor pairs, degree, then integer ID."""
    G = {v: set(row) for v, row in G.items()}
    heap = []
    rank = {}

    def add(v):
        N = G[v]
        d = len(N)
        w.charge('rank', d)
        w.charge('scan_rank',d*d)
        w.charge('heap',1,100000)
        score = d * (d - 1) - sum((len(G[i] & N) for i in N))
        entry = (int(v not in hidden), score, d, v)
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
            v = z[-1]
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
                w.charge('edges', 2, 100000)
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
            if j > 20000:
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
        if len(self.memo) >= 40000:
            raise OverflowError('memo')
        self.memo[key] = z
        return scale(d, z)

    def either(self,a,b,depth=0):
        if depth>200:raise OverflowError('depth')
        self.w.charge('either',1)
        if a==ONE or b==ONE:return ONE
        if a==ZERO or a==b:return b
        if b==ZERO:return a
        assert a[0]==b[0]==1
        key=('or',a,b)
        if key in self.memo:return self.memo[key]
        v=min(self.nodes[a[1]][0],self.nodes[b[1]][0])
        z=self.mk(v,*(self.either(self.branch(a,v,s),self.branch(b,v,s),depth+1) for s in [0,1]))
        if len(self.memo)>=40000:raise OverflowError('memo')
        self.memo[key]=z
        return z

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
            if len(self.memo) >= 40000:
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


def compile_index(V, C, order, w, hidden):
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
    nextgc = 9000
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
        value = (f.either(f.branch(value,j,0),f.branch(value,j,1))
                 if v in hidden else f.remove(value,j))
        if scope:
            pool[min(scope, key=rank.get)].append((frozenset(scope), value))
        else:
            require(value[1] == 0)
            total *= value[0]
        if len(f.nodes) > nextgc or len(f.memo) > 24000:
            f.collect(pool)
            nextgc = min(19000, len(f.nodes) + 9000)
    f.collect(pool)
    w['index'] = len(f.nodes)
    archive = pool.pop(None, [])
    require(not pool and total >= 0)
    f.unique.clear()
    return (total, archive, f)


from image672 import encode,simplify_units,Meter,target,Path
def verify(V,G,D,w):
    U,F,M=encode(V,G,D)
    fixed,rows=simplify_units(sorted(F),w)
    live=U-set(map(abs,fixed))
    hidden=(V&live) if D else set()
    graph={i:set() for i in live}
    for row in rows:
        s=set(map(abs,row))
        w.charge("initial",len(s)**2,100000)
        for i in s:graph[i].update(s-{i})
    order,width=min_fill(graph,w,hidden)
    assert set(order[:len(hidden)])==hidden
    ans,archive,f=compile_index(live,sorted(rows),order,w,hidden)
    return ans,max(width,default=0)

from coverage673 import inputs
from math import log2
import gc
if __name__=='__main__':
    V,form,types=inputs()
    for name,d in types.items():
        for k in 'GFAB':
            w=Meter()
            try:
                n,b=verify(V,form[k],d,w)
                print("exact",name,k,b,n,dict(w))
            except OverflowError as e:print("unknown",name,k,repr(e),dict(w))
            gc.collect()
