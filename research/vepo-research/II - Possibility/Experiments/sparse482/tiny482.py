from sparse482 import *
from types import SimpleNamespace
rng=Random(482)
L=Work()
tested=0
for it in range(100):
    n=4
    B=1+it%3
    s=rng.randint(1,15)
    rows={x:[rng.randint(1,6) for j in range(n)] for x in subsets(s)}
    M=SimpleNamespace(n=n,optional=s,prices=[1]*n,roots=[[(s,{x:r[i] for x,r in rows.items()})] for i in range(n)])
    C={sum(1<<i for i,v in enumerate(r) if v<=min(r)+B) for x,r in rows.items() if rng.random()<.2}
    for oracle in (False,True):
        req,E=events(M,B,C,L,oracle)
        for a in range(1,1<<n):
            losses={x:min(r[j] for j in range(n) if a>>j&1)-min(r) for x,r in rows.items()}
            assert all(a&q for q in req)==(max(losses.values())<=B)
            tested+=1
            if max(losses.values())<=B:
                for x,v in losses.items():
                    assert v==max([0]+[b+1 for b,m,y,z in E if m&x==y and not a&z])
print(tested,dict(L))
