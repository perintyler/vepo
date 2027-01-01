"""Layered binary degree reduction and independent topological solver."""
from collections import defaultdict
from itertools import product, combinations
from random import Random
from row_hint import certify


def build(triples):
    vertices = sorted(set().union(*triples))
    n, m = len(vertices), len(triples)
    assert all(len(set(t)) == 3 for t in triples)
    assert n <= 3*m and m <= n
    h = (m - 1).bit_length()
    g, level = {}, {}

    def node(d):
        v = len(g)
        g[v] = []
        level[v] = d
        return v

    def step(v):
        w = node(level[v] + 1)
        g[v].append(w)
        return w

    def tree(v, k, depth):
        if k == 1:
            while level[v] < depth:
                v = step(v)
            assert level[v] == depth
            return [v]
        return tree(step(v), k//2, depth) + tree(step(v), k-k//2, depth)

    A, B = node(0), node(0)
    u, a = step(A), step(A)
    g[B].append(u)
    ps = tree(step(u), m, h+2)
    qs = tree(a, m+n, h+3)
    for p, q in zip(ps, qs[:m]):
        d = step(q)
        g[step(p)].append(d)
    targets = {}
    for x, q in zip(vertices, qs[m:]):
        while level[q] < h+9:
            q = step(q)
        targets[x] = q
    baseline = len(g)-m  # exclude demand terminals
    demands = [g[q][0] for q in qs[:m]]
    for d in demands:
        for _ in range(5):
            d = step(d)
    ts = {x:step(q) for x,q in targets.items()}
    for t in ts.values():
        for _ in range(8):
            t = step(t)

    # Each incidence is a separate leaf on the input side of a merge tree.
    entries = defaultdict(list)
    for p, (x,y,z) in zip(ps, triples):
        fork = step(step(step(p)))
        left, right = step(fork), step(fork)
        for e, branch in ((x,left),(y,right),(z,right)):
            entries[e].append(step(branch))
    for x, leaves in entries.items():
        assert 1 <= len(leaves) <= 3
        root = node(h+9)
        g[root].append(ts[x])
        for i in range(0,len(leaves),2):
            mid = node(h+8)
            g[mid].append(root)
            for leaf in leaves[i:i+2]:
                g[leaf].append(mid)

    indeg = [0]*len(g)
    for v, edges in g.items():
        for w in edges:
            assert level[w] == level[v]+1
            indeg[w] += 1
    assert all(indeg[v] <= 2 and len(g[v]) <= 2 and indeg[v]+len(g[v]) <= 3 for v in g)
    assert all(indeg[v] > 0 for v in range(2,len(g)))
    assert max(level.values()) == h+18
    return g, baseline, ts, demands


def assignment(triples):
    choices = defaultdict(list)
    for i,t in enumerate(triples):
        for port,x in enumerate(t):
            choices[x].append((i, int(port>0)))
    best = 10**6
    for allocation in product(*choices.values()):
        # Three rows before branching, plus one for each nonempty side.
        best = min(best, 3*len({i for i,b in allocation}) + len(set(allocation)))
    return best


def minimum(g, stats, first=()):
    """Forward dynamic program. The order affects space only."""
    pred = {v:[] for v in g}
    for v,ps in g.items():
        for p in ps:
            pred[p].append(v)
    order, marked = [], set()

    def prior(v):
        if v in marked:
            return
        marked.add(v)
        for u in pred[v]:
            prior(u)
        order.append(v)

    for v in (*first,*g):
        prior(v)
    dp = {(1,2):(0,0)}
    for v in order:
        bit = 1<<v
        update = sum(1<<p for p in g[v])
        out = {}
        stats['states'] += len(dp)
        assert stats['states'] <= 5000000
        stats['width'] = max(stats['width'],len(dp))
        for (a,b),(cost,plan) in dp.items():
            left, right = bool(a&bit), bool(b&bit)
            a,b = a&~bit, b&~bit
            if left==right:
                key = (a,b)
                out[key] = min(out.get(key,(10**9,0)), (cost,plan))
            if left or right:
                key = (a | (update if left else 0), b | (update if right else 0))
                out[key] = min(out.get(key,(10**9,0)), (cost+1,plan|bit))
        dp = out
    cost, plan = dp[0,0]
    rows = {v:ps for v,ps in g.items() if plan>>v&1}
    assert len(rows)==cost and certify(rows,(0,1),(1,1)) == ((0,1),2,2)
    return cost


def cases():
    options = list(product((0,1),(2,3),(4,5)))
    for k in range(1,4):
        yield from combinations(options,k)
    gen=Random(311)
    for k in (4,5):
        for _ in range(6):
            while True:
                ts = gen.sample(options,k)
                if max(sum(x in t for t in ts) for x in range(6))<=3:
                    yield ts
                    break


def test():
    stats=defaultdict(int)
    for triples in cases():
        g, base, targets, demands = build(triples)
        n = len(targets)
        expected = base + 3*n + assignment(triples)
        cost = minimum(g,stats,[*demands,*targets.values()])
        assert expected == cost, (expected,cost,triples)
        perfect = any(len(set().union(*sub)) == n for sub in combinations(triples,n//3))
        assert (3*(cost-base-3*n)==5*n)==perfect
        stats['count']+=1
        stats['perfect']+=perfect
        stats['nodes']+=len(g)
        stats['min_reads']+=cost
        print(len(triples),n,len(g),base,cost,int(perfect))
    print(dict(stats))


if __name__=='__main__':
    test()
