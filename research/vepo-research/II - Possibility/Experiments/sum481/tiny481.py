from sum481 import *
from itertools import product
rng=Random(481)
L=Work()
for _ in range(25):
    B=_%4
    D={}
    costs={}
    for n in range(3):
        s=rng.randint(1,15)
        row={x:[rng.randint(0,4) for _ in range(3)] for x in subsets(s)}
        W=[rng.randint(1,9) for _ in range(3)]
        D[n]=s,W,{x:tuple(sum(1<<i for i,w in enumerate(v) if w<=min(v)+b) for b in range(B+1)) for x,v in row.items()}
        costs[n]={m:(sum(w for i,w in enumerate(W) if m>>i&1),[min(v for i,v in enumerate(row[x&s]) if m>>i&1)-min(row[x&s]) for x in range(16)]) for m in range(1,8)}
    z,P=solve(D,B,L)
    ref=min(sum(c for c,t in options) for options in product(*(g.values() for g in costs.values())) if max(map(sum,zip(*(t for c,t in options))))<=B)
    assert z==ref
print(25,dict(L))
# cheapest position loses on opposite values of shared x
D={n:(1,[1,3],{n:(2,3),1-n:(1,3)}) for n in range(2)}
assert solve(D,1,Work())[0]==2
assert solve({0:(1,[1,1],{0:(1,),1:(2,)})},0,Work())[0]==2
print('splits and static menus')
