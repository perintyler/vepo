from asymmetric import *
from itertools import product
from random import Random
from collections import Counter
rng=Random(178)
def close(rows):
    x=[0]
    for r in rows:x += [v|r for v in x]
    return x

def models(n,templates):
    ans=set()
    for t in templates:
        for p in product(range(len(t)),repeat=n):
            z=Design(0,t,p,0)
            rows=z.rows()
            for x,r in enumerate(close(rows)):
                k=z.masks()[z.report(x)]
                assert x&~k==k&~r==0
            if t!=STATIC:assert len(set(close(rows)))<=4
            ans.add(rows)
    return ans

def fits(rows,models):
    return any(all(not (x&~y) for x,y in zip(m,rows)) for m in models)

for n in range(1,5):
    static=models(n,[STATIC]);merge=models(n,[GROUPS,LEVELS])
    g=range(1<<n)
    masks=[(0,a,b,(1<<n)-1) for a in g for b in g if a<=b]
    choices=[[m for m in g if m>>i&1] for i in range(n)]
    easy=set()
    for rows in product(*choices):
        if len(set(close(rows)))<=4:easy.add(rows)
    counts=Counter()
    for rows in product(*choices):
        allowed=close(rows)
        s=any(all(any(not (x&~k or k&~r) for k in kk) for x,r in enumerate(allowed)) for kk in masks)
        m=fits(rows,easy)
        assert s==fits(rows,static) and m==fits(rows,merge)
        counts[s,m]+=1
    print(n,sorted(counts.items()))
    for i in range(25):
        costs=[(u,v,rng.randrange(7)) for u in range(n) for v in range(n)]
        for mode,models_set in [('merge',merge),('static',static)]:
            z=optimize(n,costs,mode)
            assert z.cost==min(sum(w for u,v,w in costs if r[u]>>v&1) for r in models_set)
print('directed cost checks',200)
