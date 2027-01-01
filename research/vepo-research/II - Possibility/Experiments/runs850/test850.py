from runs850 import *
from repair_rules import TRUE
from itertools import product
from random import Random
rng=Random(848)
keys=range(1,5)
grid=[dict(zip(keys,x)) for x in product([True,False],repeat=4)]
def check(x,y,B,F,K):
    obs={j:q for j,(p,q,c) in enumerate(K)}
    def d(x,f):
        return min(sum(v[i]!=f[i] for i in x) for v in grid if valid(v,B) and labels(x,obs)==labels(v,obs))
    result=[]
    for shared in [False,True]:
        row={}
        for l in grid:
            if not valid(l,F):continue
            for r in ([l] if shared else grid):
                if valid(r,F) and labels(r,obs)==labels(l,obs):
                    insert(row,d(x,l),d(y,r),0)
        z=solve(x,y,B,F,K,shared,Budget())
        assert (z['front'] if z else [])==[(i,j) for i,j,_ in prune(row,Budget())]
        if z:recover(x,y,B,F,K,shared,z)
        result.append(z and z['radius'])
    return result
def row():return tuple(rng.choice([1,-1,2,-2,3,-3,4,-4,TRUE,-TRUE]) for i in range(rng.randrange(1,4)))
for _ in range(300):
    x,y=rng.choices(grid,k=2)
    B={r for r in [row() for j in range(6)] if valid(x,[r]) and valid(y,[r])}
    F=B|{row() for j in range(rng.randrange(4))}
    K=[(0,row(),1) for j in range(rng.randrange(7))]
    check(x,y,B,F,K)
for n in [2,3,4]:
    x=dict.fromkeys(keys,False)
    y={i:1<i<=n for i in keys}
    B={(i,-2) for i in range(3,n+1)}|{(-i,2) for i in range(3,n+1)}
    assert check(x,y,B,B|{(1,)},[(0,(1,),1),(0,(-1,2),1)])==[1,n]
print('303 grids checked')
for _ in range(1500):
    raw=[]
    row={}
    for i in range(rng.randrange(1,18)):
        l,h=sorted(rng.choices(range(25),k=2))
        s=h+rng.randrange(30)
        raw.append((l,h,s))
        for x in range(l,h+1):insert(row,x,s-x,0)
    got=sweep(raw,Budget())
    assert [(x,s-x,0) for l,h,s in got for x in range(l,h+1)]==prune(row,Budget())
print('1500 sweeps checked')
