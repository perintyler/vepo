from itertools import product, combinations
from random import Random
from collections import Counter
from math import prod
from curvature import convex
rng=Random(125)
C=Counter()
for rep in range(1400):
    n=rng.randrange(1,5)
    h=rng.randrange(1,5 if n<4 else 4)
    costs=[[rng.randrange(-2,3) for _ in range(h)] if rep%3 else [0]*h for _ in range(n)]
    rules=[]
    for _ in range(rng.randrange(4)):
        i,j=rng.choices(range(n),k=2)
        rules.append((i,rng.randrange(h+1),j,rng.randrange(h+1)))
    gaps=[]
    for _ in range(rng.randrange(7)):
        i,j=rng.choices(range(n),k=2)
        g=[rng.randrange(-3,4)]
        for d in sorted(rng.choices(range(-3,4),k=h-1)):
            g.append(g[-1]+d)
        gaps.append((i,j,g))
    labels=list(product(range(h),repeat=n))
    val={x:sum(c[v] for c,v in zip(costs,x))+sum(g[x[j]-x[i]] for i,j,g in gaps)
         for x in labels if all(x[i]<a or x[j]>=b for i,a,j,b in rules) and all(x[i]<=x[j] for i,j,g in gaps)}
    z=convex(costs,gaps,rules)
    if not val:
        assert z is None
        C.update(infeasible=1)
        continue
    assert z.cost==min(val.values())
    winners={t for t in val if val[t]==z.cost}
    assert winners=={t for t in labels if z.optimal(t)}
    assert tuple(tuple(sorted({t[i] for t in winners})) for i in range(n))==z.domains
    options=[c for k in range(1,h+1) for c in combinations(range(h),k)]
    valid={}
    declared=set()
    for s in product(options, repeat=n):
        if all(t in winners for t in product(*s)):valid[s]=prod(map(len,s))
        if z.maximum(s):declared.add(s)
        C.update(boxes=1)
    assert z.volume==max(valid.values())
    actual={s for s in valid if valid[s]==z.volume}
    assert actual==declared
    assert z.least in actual and z.greatest in actual
    C.update(feasible=1,labels=len(labels),ties=len(actual)>1,menus=len(actual))
print(C)
