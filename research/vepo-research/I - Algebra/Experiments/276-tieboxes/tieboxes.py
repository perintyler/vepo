"""Certify cost triples and recover each distinct route through backward queries."""
from collections import Counter
from functools import lru_cache
from math import inf

from crosscost import dot,score
from offsets import bounds,HEIGHT


def le(x,y):
    return all(a<=b for a,b in zip(x,y,strict=True))


def holes(points,ceiling):
    """Maintain the maximal unclaimed integer corners after each insertion."""
    corners = {tuple(ceiling)}
    for p in points:
        candidates = set()
        for x in corners:
            if not le(p,x):
                candidates.add(x)
            else:
                for i,a in enumerate(p):
                    if a>0:
                        candidates.add(x[:i]+(a-1,)+x[i+1:])
        corners = {x for x in candidates if not any(x!=y and le(x,y) for y in candidates)}
    return sorted(corners)


def boxes(parents,masks,weights,caps,*,states=100000,terms=2000000,
          moves=250000,prices=3000000):
    """Trimmed simple DAG. Counts keyed by (work, span, pairs) upper bounds."""
    lo,hi,cheap,files = bounds(parents,masks,weights)
    heavy = {-1:0}
    low,high,width = {-1:Counter()},{-1:Counter()},{-1:()}
    extra,local = {},{}
    for v,row in enumerate(parents):
        if not row or len(set(row))!=len(row):
            raise ValueError("trimmed simple DAG required")
        heavy[v] = max(heavy[i]+weights[i,v] for i in row)
        for i in row:
            add = Counter(files[i,v])
            x,y = low[i]+add,high[i]+add
            low[v] = low[v]&x if v in low else x
            high[v] = high[v]|y if v in high else y
        width[v] = tuple((high[v]-low[v]).items())
        for i in row:
            z = low[i]+Counter(files[i,v])-low[v]
            extra[i,v] = z
            local[i,v] = score(z)
    cache = {}
    nodes = [(0,()),(1,())]
    stats = Counter()

    def spend(key,amount,limit):
        stats[key] += amount
        if stats[key]>limit:
            raise OverflowError((key,dict(stats)))

    @lru_cache(maxsize=10000)
    def lower(v,values):
        if not values:
            return 0
        spend('prices',len(parents[v]),prices)
        c = dict(values)
        return min(local[i,v]+dot(c,extra[i,v])+lower(i,tuple((f,c[f]) for f,_ in width[i]))
                   for i in parents[v])

    def query(v,b,h,d,q,c):
        if b<cheap[v] or h<lo[v].get(HEIGHT,0) or q<0:
            return 0
        b = min(b,heavy[v])
        if h>=min(b,hi[v].get(HEIGHT,0)):
            h = inf
        live = {}
        for f,t in d.items():
            if t<lo[v].get(f,0):
                return 0
            if t<min(b,h,hi[v].get(f,0)):
                live[f] = t
        if v==-1:
            return 1
        if q!=inf and q>=sum(n*c[f]+n*(n-1)//2 for f,n in width[v]):
            q = inf
        values = () if q==inf else tuple(c.items())
        if q!=inf and lower(v,values)>q:
            return 0
        key = v,b,h,tuple(sorted(live.items())),q,values
        if key in cache:
            return cache[key]
        spend('states',1,states)
        spend('terms',len(live)+len(values),terms)
        arcs = []
        for i in parents[v]:
            spend('moves',1,moves)
            edge = i,v
            w = weights[edge]
            fresh = live.copy()
            deadline = h
            for f in files[edge]:
                deadline = min(deadline,fresh.pop(f,inf))
            if deadline<w:
                continue
            if deadline!=inf:
                for f in files[edge]:
                    fresh[f] = deadline-w
            remaining = q
            prev = {}
            if q!=inf:
                z = extra[edge]
                remaining -= local[edge]+dot(c,z)
                prev = {f:c[f]+z[f] for f,_ in width[i]}
            child = query(i,b-w,h,fresh,remaining,prev)
            if child:
                arcs.append((edge,child))
        cache[key] = len(nodes) if arcs else 0
        if arcs:
            nodes.append((sum(nodes[r][0] for _,r in arcs),tuple(arcs)))
        return cache[key]

    last = len(parents)-1
    initial = {f:low[last][f] for f,_ in width[last]}
    roots = [query(last,b,h,{},q-score(low[last]),initial) for b,h,q in caps]
    lower.cache_clear()
    return nodes,roots,dict(stats)
