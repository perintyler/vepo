from policy import Solver
from pathlib import Path
import hashlib
src=(Path(__file__).parent.parent/'attempt115/test.py').read_bytes()
ns={}
exec(src.decode().split('first=True')[0],ns)
full=ns['full']
p,q,r=[Solver(s) for s in ('full','delay','ends')]
seen={}
for n in range(1,13):
    for k in range(1,n+1):
        for d in range(1,n+1):
            if n<=8:
                items=full(n,0,d,k)
                bs=sorted(set(x for a,v in items for x in [max(a-1,0),a]))
            else:bs=[ns['f'](n,d,k)]
            for b in bs:
                args=(n,0,d,k,b)
                x=p.plan(*args)[0]
                if n<=8:assert x==min((y for z,y in items if z<=b),default=float('inf')),(args,x,items)
                for y in (q,r):
                    if y.variant in seen:continue
                    v=y.plan(*args)[0]
                    if v!=x:seen[y.variant]=args,x,v
    cost=sum(s.steps for s in (p,q,r))+sum(ns['stats'].values())
    print(n,cost,seen,flush=True)
    assert cost<1900000
    if cost>=680000:break
print('seven',p.plan(7,0,3,2,6))

