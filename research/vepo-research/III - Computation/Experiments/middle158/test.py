from math import comb
from itertools import combinations
from collections import Counter
from random import Random
rng=Random(158)
stats=Counter()
def step(name,n=1):
    stats[name]+=n
    assert stats.total()<=4000000
def middle(q):
    t=q-2
    k=2
    while comb(k,k//2)<q-1:k+=1
    r=k//2
    L=t+r
    n=t+k
    m=(L-1)*(q-1)+1
    return t,k,r,L,n,m
for q in (3,4,5,6,8,16,32,64,128,256,1024,65536):
    t,k,r,L,n,m=middle(q)
    print('width n groups layers_per_group opt gap ratio',q,n,comb(n,t),m,n,t,1+t/n)
    if q>8:continue
    layers=list(combinations(range(n),t))
    assert len(layers)<400000
    codes=list(combinations(range(k),r))[:q-1]
    omitted=[]
    for B in layers:
        outside=sorted(set(range(n))-set(B))
        omitted.append([set(B)|{outside[i] for i in code} for code in codes])
        step('block')
    for i,B in enumerate(layers):
        # each layer cyclically leaves at least one option unvisited
        visits=[[] for _ in range(q-1)]
        for j in range(m):
            visits[(i+j)%(q-1)].append(j)
            step('prefix')
        a=max(range(q-1),key=lambda x:len(visits[x]))
        assert len(visits[a])>=L
        active=omitted[i][a]
        assert set(B)<=active and len(active)==L
        for b,block in enumerate(omitted):
            U=[x for x,V in enumerate(block) if active<=V]
            step('suffix',len(block))
            assert len(U)<=1 and (b!=i or U==[a])
        assert n-L+t+L==n+t
for n in (5,8,12,20,32,64,128,256,1024,65536):
    k=2
    while comb(k,k//2)<=n:k+=1
    if k>=n:continue
    r=k//2
    L=n-k+r
    t=n-k
    print('flat n active t width ratio',n,L,t,1+L*comb(n,L),1+t/n)
    if n>12:continue
    candidates=list(combinations(range(n),L))
    assert len(candidates)<400000
    for B in combinations(range(n),t):
        hit={rng.choice(candidates) for _ in B}
        feasible=[V for V in candidates if set(B)<=set(V) and V not in hit]
        step('flat',len(candidates))
        assert feasible
        V=feasible[0]
        assert [A for A in candidates if set(V)<=set(A)]==[V]
        step('flat',len(candidates))
        # all L untouched options must be probed in addition to n-L overrides
        assert t+L+n-L==n+t
print(stats)
