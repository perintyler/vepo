from itertools import permutations,combinations_with_replacement
from collections import Counter
from functools import cache
from permutation import _cuts
from test_permutation import panel,solve
ops=0
def step():
    global ops
    assert ops<350000
    ops+=1
def wave(m,C):
    return tuple((i,j) for i,x in enumerate(m) for j in range(x,i) if any(j<c<=i for c in C))
@cache
def first(m):
    a=0
    sets=[[],[],[]]
    parity=1
    n=len(m)
    while a<n:
        b=a+1
        while b<n and m[b]<=a:b+=1
        if b<n:sets[0].append(b)
        if b-a>1:sets[parity].append((a+b)//2)
        parity=3-parity
        a=b
    return max((wave(m,C) for C in sets),key=len)
def alternate(p):
    m=(0,)*len(p)
    depth=cost=0
    while B:=first(m):
        depth+=1
        cost+=len(B)
        rows={i for i,j in B if p[i]==j}
        cols={p[i] for i in rows}
        M=list(m)
        for i,j in B:M[i]=max(M[i],j+1)
        m=tuple(x-sum(j<x for j in cols) for i,x in enumerate(M) if i not in rows)
        p=tuple(j-sum(c<j for c in cols) for i,j in enumerate(p) if i not in rows)
    assert p==tuple(range(len(p)))
    return depth,cost
for n in range(1,8):
    ratio=1
    for m in combinations_with_replacement(range(n),n):
        if any(x>i for i,x in enumerate(m)):continue
        h=sum(i-x for i,x in enumerate(m))
        if not h:continue
        edges=[(i,j) for i,x in enumerate(m) for j in range(x,i)]
        value=0
        for mask in range(1<<(n-1)):
            step()
            counts=[(mask&((1<<i)-(1<<j))).bit_count() for i,j in edges]
            if max(counts)<=1:value=max(value,sum(counts))
        C=_cuts(m)
        assert all(sum(j<c<=i for c in C)<=1 for i,j in edges)
        assert len(wave(m,C))==value and value*5>=h
        ratio=min(ratio,value/h)
    print('cuts',n,ratio,ops,flush=True)
for n in range(2,9):
    counts=Counter()
    w=d=0
    for p in permutations(range(n)):
        step()
        r=solve(panel(p))
        assert p==r.columns and r.sources<=n*(n-1)//2
        dep,cost=alternate(p)
        counts[len(r.batches),dep]+=1
        w+=r.sources
        d+=cost
    print('side',n,'dp simple',w,d,sorted(counts.items()),ops,flush=True)
