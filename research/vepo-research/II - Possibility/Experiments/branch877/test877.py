from branch877 import *
from random import Random
from itertools import product
from route_address import interval_order
rng=Random(877)
checked=hits=cert=0
for t in range(300):
    V=range(1,6)
    x={i:rng.choice([True,False]) for i in V}
    y={i:not v for i,v in x.items()}
    def row():return tuple(rng.choice([-1,1])*rng.choice(V) for _ in range(rng.randint(1,3)))
    H={c for c in [row() for j in range(6)] if valid(x,[c]) and valid(y,[c])}
    K=[(0,row(),1) for j in range(rng.randrange(8))]
    obs={j:q for j,(_,q,v) in enumerate(K)}
    points=[dict(zip(V,q)) for q in product([True,False],repeat=len(V))]
    grid=defaultdict(set)
    for p in points:
        if valid(p,H):
            s=labels(p,obs)
            grid[tuple(j in s for j in obs)].add(sum(p[i]!=x[i] for i in V))
    z=Branch(x,H,K,Budget())
    assert z.counts==Counter(map(min,grid.values()))
    for k,v in grid.items():
        changes=labels(x,obs)^{j for j in obs if k[j]}
        d,rank=z.address(changes,Budget())
        assert d==min(v) and z.select(d,rank,Budget())==changes
        checked+=1
    try:interval_order(x,H,K,Budget())
    except OverflowError:continue
    cert+=1
    good=sorted(k for k,v in grid.items() if 2 in v or 3 in v)
    for i,k in enumerate(good):
        out={}
        state=select_at(x,y,H,K,2,3,i,out)
        assert out['volume']==len(good) and tuple(j in labels(state,obs) for j in obs)==k
        hits+=1
assert Branch({1:False,2:False,3:False},{(1,2)},[(0,(3,),1)],Budget()).counts=={1:1,2:1}
print(checked,cert,hits)
