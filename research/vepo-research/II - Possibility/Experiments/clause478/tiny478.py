from clause478 import *
from itertools import product
rng=Random(478)
L=Work()
for _ in range(100):
    D={}
    costs={}
    base=0
    for n in range(3):
        s=rng.randint(1,15)
        row={x:[rng.randint(0,4) for _ in range(3)] for x in subsets(s)}
        W={1<<i:rng.randint(1,9) for i in range(3)}
        values={}
        near=set()
        mapping={}
        for x,a in row.items():
            near.add(sum(1<<i for i,v in enumerate(a) if v<=min(a)+1))
            z=sum(1<<i for i,v in enumerate(a) if v==min(a))
            mapping[x]=1<<values.setdefault(z,len(values))
        D[n]=s,W,list(values),near,mapping
        costs[n]={m:(sum(W[b] for b in bits(m)),[min(v for i,v in enumerate(row[x&s]) if m>>i&1)-min(row[x&s]) for x in range(16)]) for m in range(1,8)}
        base+=min(v for v,r in costs[n].values() if not any(r))
    z,P=optimize(D,L)
    ref=min(sum(c for c,t in options) for options in product(*(g.values() for g in costs.values())) if max(map(sum,zip(*(t for c,t in options))))<=1)
    assert base-z==ref
    assert max(map(sum,zip(*(costs[i][v[1]][1] for i,v in P.items()))))<=1
print(100,dict(L))
