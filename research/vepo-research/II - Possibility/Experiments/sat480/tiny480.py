from sat480 import *
from itertools import product
rng=Random(480)
L=Work()
for _ in range(25):
    D={}
    costs={}
    for n in range(3):
        s=rng.randint(1,15)
        row={x:[rng.randint(0,4) for _ in range(3)] for x in subsets(s)}
        W=[rng.randint(1,9) for _ in range(3)]
        D[n]=s,W,{x:tuple(sum(1<<i for i,w in enumerate(v) if w<=min(v)+b) for b in (0,1)) for x,v in row.items()}
        costs[n]={m:(sum(w for i,w in enumerate(W) if m>>i&1),[min(v for i,v in enumerate(row[x&s]) if m>>i&1)-min(row[x&s]) for x in range(16)]) for m in range(1,8)}
    z,P=solve(D,L)
    ref=min(sum(c for c,t in options) for options in product(*(g.values() for g in costs.values())) if max(map(sum,zip(*(t for c,t in options))))<=1)
    assert z==ref
print(25,dict(L))
