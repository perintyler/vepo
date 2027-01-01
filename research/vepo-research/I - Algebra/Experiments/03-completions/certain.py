"""Decide whether all completions agree, returning an explicit adversarial fan on failure."""
from collections import deque,Counter
from itertools import product,permutations
from math import inf

def distances(g):
    d=[]
    for x in range(len(g)):
        row=[inf]*len(g)
        row[x]=0
        queue=deque([x])
        while queue:
            u=queue.popleft()
            for v in g[u]:
                if row[v]==inf:
                    row[v]=row[u]+1
                    queue.append(v)
        d.append(row)
    return d

def observe(d,xs):
    heads=tuple(dict.fromkeys(x for x in xs if all(x==y or d[y][x]==inf for y in xs)))
    def nearest(inputs):
        if len(inputs)<2: return None
        total,k=min((sum(d[x][v] for x in inputs), v) for v in range(len(d)))
        return None if total==inf else k
    return heads, nearest(heads),nearest(xs)

def challenge(g,pending,xs,stale=False):
    """IDs ordered 0..n-1, fresh ID ranked -1. Return None for a proof, else (target, new edges)."""
    d=distances(g)
    heads,core,raw=observe(d,xs)
    for v in [*range(len(g)),-1]:
        allowed=[p for p in pending if v==-1 or d[v][p]==inf]
        if not allowed: continue
        def attack(): return v,tuple((p,v) for p in allowed)
        lower={s:min(d[s][v] if v!=-1 else inf,1+min(d[s][p] for p in allowed)) for s in set(xs)}
        if v in heads and any(s!=v and lower[s]!=inf for s in heads):
            return attack()
        for inputs,w in [(heads,core),(xs,raw)]:
            if len(inputs)<2 or v==w: continue
            score=sum(lower[s] for s in inputs)
            if score==inf: continue
            if w is None: return attack()
            suffix=inf if v==-1 or stale else d[v][w]
            protected=sum(min(d[s][w],lower[s]+suffix) for s in inputs)
            if (score,v)<(protected,w): return attack()
    return None

def dags(n):
    result=set()
    for order in permutations(range(n)):
        arcs=[(x,y) for i,x in enumerate(order) for y in order[:i]]
        for mask in range(1<<len(arcs)):
            g=[[] for _ in order]
            for i,(x,y) in enumerate(arcs):
                if mask>>i&1: g[x].append(y)
            result.add(tuple(tuple(sorted(ps)) for ps in g))
    return sorted(result)

def replay():
    stats=Counter()
    for n in range(1,4):
        complete=[(h,distances(h)) for h in dags(n+1)]
        for g in dags(n):
            d=distances(g)
            for mask in range(1<<n):
                pending=[v for v in range(n) if mask>>v&1]
                if any(g[v] for v in pending): continue
                # Relabel old IDs 1..n. Vertex zero is a completely free additional ID.
                worlds=[m for h,m in complete if all(v in pending or tuple(p+1 for p in g[v])==h[v+1] for v in range(n))]
                for length in range(1,4):
                    for xs in product(range(n),repeat=length):
                        old=tuple(s+1 for s in xs)
                        expected=observe(distances(((),)+tuple(tuple(p+1 for p in ps) for ps in g)),old)
                        actual=[observe(m,old)==expected for m in worlds]
                        stats['completion_pairs']+=len(worlds)
                        stats['queries']+=1
                        result=challenge(g,pending,xs)
                        assert (result is None)==all(actual),(g,pending,xs,result)
                        if result:
                            v,edges=result
                            h=[[]]+[[p+1 for p in ps] for ps in g]
                            for s,t in edges: h[s+1].append(t+1)
                            assert observe(distances(h),old)!=expected
                            stats['witness']+=1
                        else:
                            stats['certified']+=1
                            stats['saved_by_coupling']+=challenge(g,pending,xs,True) is not None
    print(dict(stats))
    # Strict reviewer example. IDs w=0, v=1, a1=2, a2=3, u1=4, u2=5, b=6, pending=7.
    g=((),(0,),(0,4),(0,5),(1,),(1,),(7,8),(),(9,),(10,),(11,),(0,))
    xs=(2,3,6)
    print('full observation',challenge(g,[7],xs),'stale',challenge(g,[7],xs,True))
    # A pending branch can reach a1 itself, invalidating the heads even when its raw winner is stable.
    # Ensure heads invariant by giving both fixed branches access to the pending vertex;
    # this may make a fresh competitor possible. Instead demonstrate the comparison alone.
    print('raw scores before/after')
    for ps in [(),(1,)]:
        d=distances(g[:7]+(ps,)+g[8:])
        print([sum(d[s][t] for s in xs) for t in (0,1)])
if __name__=='__main__': replay()
