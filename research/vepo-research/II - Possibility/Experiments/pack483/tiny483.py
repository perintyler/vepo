from pack483 import *
from itertools import product
from types import SimpleNamespace
rng=Random(483)
L=Work()
for it in range(40):
    F={}
    base={}
    ref={}
    for n in range(3):
        s=rng.randint(1,15)
        rows={x:[rng.randint(0,4) for j in range(3)] for x in subsets(s)}
        W=[rng.randint(1,9) for i in range(3)]
        M=SimpleNamespace(n=3,optional=s,prices=W,roots=[[(s,{x:r[i] for x,r in rows.items()})] for i in range(3)])
        req,e=events(M,2,set(),L,True)
        F[n]=W,req,e
        ref[n]={a:[min(v for i,v in enumerate(rows[x&s]) if a>>i&1)-min(rows[x&s]) for x in range(16)] for a in range(1,8) if all(q&a for q in req)}
        base[n]=min(cost(W,a) for a,t in ref[n].items() if not any(t))
    h,items=dual(F,base,L)
    z,_=bound(items,L)
    for row in product(*ref.values()):
        peak=min(3,max(map(sum,zip(*(ref[n][a] for n,a in enumerate(row))))))
        assert peak==check(F,dict(enumerate(row)),L)
        if peak<=2:assert sum(base[n]-cost(F[n][0],a) for n,a in enumerate(row))<=h+z
F={0:([1,1],[3],[(0,1,0,2)]),1:([1,1],[3],[(0,2,0,2)]),2:([1,1],[3],[(0,1,1,2),(0,2,2,2)])}
assert check(F,{0:1,1:1,2:1},L)==2
print(40,dict(L))
