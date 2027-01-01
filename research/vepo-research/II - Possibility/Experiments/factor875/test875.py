from factor875 import *
from random import Random
from itertools import product
rng=Random(875)
checked=paths=0
for _ in range(100):
    V=range(1,6)
    x={i:rng.choice([True,False]) for i in V}
    y={i:not v for i,v in x.items()}
    def row():return tuple(rng.choice([-1,1])*rng.choice(V) for _ in range(rng.randint(1,3)))
    H={c for c in [row() for j in range(5)] if valid(x,[c]) and valid(y,[c])}
    K=[(0,row(),1) for j in range(rng.randrange(7))]
    obs={j:q for j,(_,q,v) in enumerate(K)}
    points=[dict(zip(V,t)) for t in product([False,True],repeat=5)]
    grid={}
    for a in points:
        if not valid(a,H):continue
        act=labels(a,obs)
        pattern=tuple(j in act for j in obs)
        grid.setdefault(pattern,set()).add(sum(a[i]!=x[i] for i in x))
    def visit(p,j,rows):
        global checked
        expected=len(rows),sum(min(d)<=2 for d in rows.values())
        assert p.cache==expected==p.count()
        checked+=1
        if j==len(K):return
        for bit in [True,False]:
            got,undo=p.trial(j,bit)
            sub={k:v for k,v in rows.items() if k[j]==bit}
            assert got==(len(sub),sum(min(d)<=2 for d in sub.values()))
            if sub:visit(p,j+1,sub)
            p.undo(undo)
            assert p.cache==expected
    visit(Dynamic(x,H,K,2,Budget()),0,grid)
    for i,pat in enumerate(sorted(k for k,v in grid.items() if 2 in v or 3 in v)):
        try:
            with patch('route_address.Prefix',Dynamic):z=select(x,y,H,K,2,3,i,{})
        except OverflowError:break
        assert tuple(j in labels(z,obs) for j in obs)==pat
        paths+=1
print(checked,paths)
