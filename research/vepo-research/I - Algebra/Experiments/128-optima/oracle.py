from collections import Counter
from itertools import combinations,product
from math import prod
from random import Random
from optima import recover,autonomy
from prices import candidates,quantize,check
rng=Random(128)
C=Counter()
for rep in range(850):
    h=rng.randrange(1,5)
    n=rng.randrange(1,5 if h<=3 else 4)
    costs=[[rng.randint(-1,1) for _ in range(h)] for _ in range(n)]
    edges=[(i,j,rng.randrange(4)) for i,j in combinations(range(n),2) if rng.randrange(2)]
    if edges and rep%7==0:edges.append(edges[-1])
    vals={x:sum(c[y] for c,y in zip(costs,x))+sum(w for i,j,w in edges if x[i]!=x[j])
          for x in product(range(h),repeat=n) if all(x[i]<=x[j] for i,j,w in edges)}
    opt=min(vals.values())
    winners={x for x in vals if vals[x]==opt}
    x=min(winners)
    for _,f in candidates(costs,edges,x,passes=24,omega=1.5):pass
    q=128
    p=quantize(f,q)
    r=check(costs,edges,x,q,p)
    if not r.certified:
        C.update(uncertified=1)
        continue
    z=recover(costs,edges,x,q,p)
    assert all(z.accepts(t) for t in winners)
    if not z.exact:
        C.update(abstain=1)
        continue
    assert winners=={t for t in product(range(h),repeat=n) if z.accepts(t)}
    a=autonomy(z)
    assert a.schedules==len(winners)
    menus=[c for k in range(1,h+1) for c in combinations(range(h),k)]
    valid={m:prod(map(len,m)) for m in product(menus,repeat=n)
           if all(t in winners for t in product(*m))}
    assert a.volume==max(valid.values())==valid[a.menus]
    assert a.largest==sum(v==a.volume for v in valid.values())
    C.update(problems=1,menus=len(menus)**n,labels=h**n,local=a.tested,ambig=a.largest>1)
print(C)
