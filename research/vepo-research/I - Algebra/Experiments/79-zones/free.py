from split import _solve
from zones import optimize_zones
from once import _emit
from collections import Counter
from random import Random
from itertools import product
rng=Random(792)
C=Counter()
def test(p,w,e):
    k=len(p)
    rows=[_emit(p,{j for j in range(k) if m>>j&1}) for m in range(1<<k)]
    q=optimize_zones(p,0,extra=e,token_cost=w.get,work=C)
    assert all(_emit(q,{j for j in range(k) if m>>j&1})==r for m,r in enumerate(rows))
    value=sum(e*(len(g)==3)+sum(w[t] for v in (g if len(g)==1 else g[1:]) for t in v) for g in q)
    full=Counter()
    opt=_solve(rows,list(range(k)),w,0,e,'complement',500000,10000,full)
    assert full['cost']==value,(p,w,e,q,opt,value,full)
    C.update(cases=1,cells=full['cells'],expanded=full['expanded'])
for row in product(['','a','b'],repeat=6):
    test([(i,row[2*i],row[2*i+1]) for i in range(3)],dict(a=1,b=3),2)
for _ in range(1250):
    k=rng.randint(2,4)
    p=[(i,*[''.join(rng.choices('ab',k=rng.randint(0,5))) for _ in range(2)]) for i in range(k)]
    test(p,dict(a=3,b=7),rng.randint(0,7))
print(C)
