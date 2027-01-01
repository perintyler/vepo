from forecast import Forecast
from itertools import product
from collections import Counter
from random import Random
rng=Random(159)
cost=Counter()
def step(name,n=1):
    cost[name]+=n
    assert cost.total()<=5000000
for n in range(1,14):
    G=Forecast(n)
    mn=n
    for v in product((0,1),repeat=n):
        hit=sum(G(v[:i])==v for i in range(n))
        step('prediction',n*n)
        mn=min(mn,v.count(0)+hit)
    assert mn==G.d
    print('min',n,mn)
# Original absent, a live row certifies at least one choice per layer.
def trial(n,G,v,q,h):
    A=[i for i in range(n) if v[i]]
    if not A:return
    B=set(range(q))
    edits=[[{rng.randrange(q) for k in range(rng.randrange(1,4))} for j in range(h)] for i in range(n)]
    def outside(rows,j):return B-set.union(*(edits[i][j] for i in rows))
    U=[outside(A,j) for j in range(h)]
    M=[{b for b in u if rng.random()<.27} for u in U]
    known=[set() for j in range(h)]
    passed=False
    def probe(i,guess):
        nonlocal passed
        step('columns')
        if not v[i]:return
        for j in range(h):known[j]|=edits[i][j]
        for j in range(h):
            step('steps')
            missing=B-known[j]
            if not missing:continue
            pref=outside(guess,j)-known[j] if guess else set()
            b=min(pref or missing)
            known[j].add(b)
            if b in M[j]:return
        passed=True
    g=0
    for i in range(n):
        w=G(v[:i])
        step('ranking',n)
        probe(i,[j for j,y in enumerate(w) if y] if w else [])
        g+=int(w==v)
    extra=0
    while not passed or any(s!=B for s in known):
        probe(A[0],A)
        extra+=1
    T=max(1+sum(map(len,M)),max(len(U[i])+sum(map(len,M[:i])) for i in range(h)))
    assert extra<=max(0,T-g)
    excess=n+extra-(n-len(A)+max(len(A),T))
    assert 0<=excess<=n-G.d
    return excess
for n in (2,3,5,8,10):
    G=Forecast(n)
    vals=[trial(n,G,v,3+rng.randrange(24),1+rng.randrange(9)) for v in product((0,1),repeat=n) for _ in range(3) if any(v)]
    print('packed',n,len(vals),max(vals),n-G.d)
print(cost)
