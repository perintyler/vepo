from itertools import combinations,product
from random import Random
from collections import Counter
from prices import check,candidates,quantize
rng=Random(127)
C=Counter()
for rep in range(1200):
    h=rng.randint(1,4)
    n=rng.randint(1,6)
    rows=[[rng.randint(-5,5) for p in range(h)] for i in range(n)]
    edges=[(i,j,rng.randint(0,5)) for i,j in combinations(range(n),2) if rng.randrange(2)]
    def score(x):
        return sum(c[y] for c,y in zip(rows,x))+sum(w for i,j,w in edges if x[i]<x[j])
    values={x:score(x) for x in product(range(h),repeat=n) if all(x[i]<=x[j] for i,j,w in edges)}
    opt=min(values.values())
    x=min(values,key=values.get)
    scale=rng.randint(1,30)
    prices=[[rng.randint(-10,10) for _ in range(h-1)] for e in edges]
    a=check(rows,edges,rng.choice(list(values)),scale,prices)
    assert a.lower<=scale*opt<=scale*a.price
    for t,tab in candidates(rows,edges,x,passes=24,omega=1.5):pass
    scale=1024
    prices=quantize(tab,scale)
    r=check(rows,edges,x,scale,prices)
    assert r.lower<=opt*scale
    for v,c in values.items():
        gap=sum(row[b] for row,b in zip(r.unary,v))
        for (i,j,w),row,m in zip(edges,prices,r.offsets):
            f=(0,)+row
            d=(v[i]<v[j])*w*scale+f[v[i]]-f[v[j]]-m
            assert d>=0
            gap+=d
        assert c*scale==gap+r.lower
    bad=max(values,key=values.get)
    if values[bad]>opt:
        assert not check(rows,edges,bad,scale,prices).certified
        C.update(reject=1)
    C.update(problems=1,accepted=r.certified,labels=h**n,legal=len(values))
print(C)
