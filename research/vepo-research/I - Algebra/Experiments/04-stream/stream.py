"""Exact universal comparison decision on bounded pending sets. No pairwise matrix."""
from math import inf
from collections import Counter,deque

def bfs(g,x):
    d=[inf]*len(g)
    q=deque([x])
    d[x]=0
    while q:
        u=q.popleft()
        for v in g[u]:
            if d[v]==inf:
                d[v]=d[u]+1
                q.append(v)
    return d

def invariant(g,pending,xs):
    if len(pending)>64: raise ValueError("use full replay for wider frontiers")
    parents_left=list(map(len,g))
    children=[[] for _ in g]
    for v,ps in enumerate(g):
        for p in ps: children[p].append(v)
    order=[i for i,n in enumerate(parents_left) if not n]
    for v in order:
        for c in children[v]:
            parents_left[c]-=1
            if not parents_left[c]: order.append(c)
    if len(order)!=len(g): raise ValueError('cyclic')
    weights=Counter(xs)
    # Mark strict ancestors of any input.
    hit=[False]*len(g)
    for v in reversed(order):
        if hit[v] or v in weights:
            for p in g[v]: hit[p]=True
    heads=[x for x in weights if not hit[x]]
    baseline=[[0]*len(g) for _ in range(2)]
    any_pending=0
    common_pending=(1<<len(pending))-1
    for x,m in weights.items():
        d=bfs(g,x)
        if not hit[x]:
            mask=sum(1<<j for j,p in enumerate(pending) if d[p]!=inf)
            any_pending |= mask
            common_pending &= mask
        for v,z in enumerate(d):
            baseline[0][v]+=m*z
            if not hit[x]: baseline[1][v]+=z
    if any_pending!=common_pending: return False
    if not any_pending: return True
    active=[]
    for arity,old in zip((len(xs),len(heads)),baseline):
        if arity<2: continue
        score,w=min((z,i) for i,z in enumerate(old))
        if score==inf: w=None
        active.append((old is baseline[1],w,bfs(children,w) if w is not None else None,[0]*(len(g)+1),[0]*(len(g)+1)))
    for x,m in weights.items():
        d=bfs(g,x)
        # Fresh ID is index -1. Reorder bits per source so the least eligible
        # bit is the first pending vertex on a cheapest possible detour.
        ps=sorted(pending,key=d.__getitem__)
        all_bits=(1<<len(ps))-1
        masks=[0]*(len(g)+1)
        for j,p in enumerate(ps): masks[p]=1<<j
        for v in order:
            for c in children[v]: masks[c]|=masks[v]
        for v in range(-1,len(g)):
            eligible=all_bits ^ masks[v]
            route=inf
            if eligible:
                j=(eligible & -eligible).bit_length()-1
                route=1+d[ps[j]]
            lower=route if v==-1 else min(d[v],route)
            for core,w,suffix,challenger,incumbent in active:
                if core and hit[x]: continue
                weight=1 if core else m
                challenger[v]+=weight*lower
                if w is not None: incumbent[v]+=weight*min(d[w],lower+(suffix[v] if v!=-1 else inf))
    return all((left[v]==inf if w is None else (left[v],v)>=(right[v],w))
               for core,w,suffix,left,right in active for v in range(-1,len(g)))
