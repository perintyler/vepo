from itertools import product,combinations
from random import Random
from collections import Counter
from math import prod
from lattice import checkpoint,_log_sizes
rng=Random(124)
C=Counter()
for rep in range(1600):
    n=rng.randrange(1,5)
    D=[rng.randrange(1,5) for _ in range(n)]
    costs=[[rng.randrange(-1,2) for _ in range(m)] if rep%3 else [0]*m for m in D]
    rules=[]
    for _ in range(rng.randrange(8)):
        i,j=rng.choices(range(n),k=2)
        rules.append((i,rng.randrange(D[i]+1),j,rng.randrange(D[j]+1)))
    labels=list(product(*(range(m) for m in D)))
    val={row:sum(c[v] for c,v in zip(costs,row)) for row in labels if all(row[i]<a or row[j]>=b for i,a,j,b in rules)}
    z=checkpoint(costs,rules)
    if not val:
        assert z is None
        C.update(infeasible=1)
        continue
    assert z.cost==min(val.values())
    winners={t for t in val if val[t]==z.cost}
    assert winners=={t for t in labels if z.optimal(t)}
    assert tuple(tuple(sorted({t[i] for t in winners})) for i in range(n))==z.domains
    options=[[c for k in range(1,d+1) for c in combinations(range(d),k)] for d in D]
    valid={}
    declared=set()
    for s in product(*options):
        if all(t in winners for t in product(*s)):valid[s]=prod(map(len,s))
        if z.maximum(s):declared.add(s)
        C.update(boxes=1)
    assert max(valid.values())==z.volume
    actual={s for s in valid if valid[s]==z.volume}
    assert actual==declared
    assert z.least in actual and z.greatest in actual
    for t in actual:
        for u,v,w in zip(z.least,t,z.greatest):
            assert u[0]<=v[0]<=w[0] and u[-1]<=v[-1]<=w[-1]
    C.update(feasible=1,labels=len(labels),ties=len(actual)>1,menus=len(actual))
T=_log_sizes([10]*6)
value={}
for m in product(range(1,11),repeat=5):
    volume=prod(m)
    score=sum(T[i] for i in m)
    assert value.setdefault(volume,score)==score
assert all(a<b for a,b in zip(sorted(value.values()),sorted(value.values())[1:]))
assert sorted(value,key=value.get)==sorted(value)
print(C,len(value))
