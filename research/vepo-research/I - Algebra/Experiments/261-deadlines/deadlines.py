"""Count paths and edge multiplicities under joint work and height caps."""
from collections import Counter
from math import inf

from offsets import bounds, HEIGHT


def compile_caps(parents,masks,weights,caps,*,limit=100000,moves=250000,terms=2000000):
    lo,hi,cheap,files = bounds(parents,masks,weights)
    heavy = {-1:0}
    for j,row in enumerate(parents):
        if j in cheap:
            heavy[j] = max(heavy[i]+weights[i,j] for i in row if i in cheap)
    cache = {}
    # Handle 0 is failure. Handle 1 is the unique empty path.
    nodes = [(0,()), (1,())]
    states = visits = retained = hits = 0

    def stats():
        return states, visits, retained, hits, len(nodes)-2

    def query(v,b,h,d):
        nonlocal states,visits,retained,hits
        if v not in cheap or b < cheap[v] or h < lo[v].get(HEIGHT,0):
            return 0
        b = min(b,heavy[v])
        if h >= min(b,hi[v].get(HEIGHT,0)):
            h = inf
        live = []
        for f,x in d.items():
            if x < lo[v].get(f,0):
                return 0
            if x < min(b,h,hi[v].get(f,0)):
                live.append((f,x))
        if v == -1:
            return 1
        key = v,b,h,tuple(sorted(live))
        if key in cache:
            hits += 1
            return cache[key]
        states += 1
        retained += len(live)
        if states>limit or retained>terms:
            raise OverflowError(("table",stats()))
        arcs = []
        total = 0
        for u in parents[v]:
            if u not in cheap:
                continue
            visits += 1
            if visits>moves:
                raise OverflowError(("visits",stats()))
            e = u,v
            cost = weights[e]
            fresh = dict(live)
            deadline = h
            for f in files[e]:
                deadline = min(deadline,fresh.pop(f,inf))
            if deadline < cost:
                continue
            if deadline < inf:
                for f in files[e]:
                    fresh[f] = deadline-cost
            child = query(u,b-cost,h,fresh)
            if child:
                arcs.append((e,child))
                total += nodes[child][0]
        cache[key] = len(nodes) if total else 0
        if total:
            nodes.append((total,tuple(arcs)))
        return cache[key]

    roots = [query(len(parents)-1,b,h,{}) for b,h in caps]
    return nodes, roots, stats()


def frequency(nodes,root):
    """Return count and one marginal for each edge occurring on accepted paths."""
    suf = Counter({root:1})
    result = Counter()
    for k in range(root,1,-1):
        if k not in suf:
            continue
        for e,child in nodes[k][1]:
            result[e] += suf[k]*nodes[child][0]
            suf[child] += suf[k]
    return nodes[root][0],result
