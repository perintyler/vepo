from opt559 import *
from random import Random
rng=Random(559)
w=Work()
for i in range(500):
    G=[]
    for j in range(rng.randint(1,7)):
        G.append([(0,0,0)]+[(rng.randint(-9,12),rng.randrange(10),(h+1)<<(j*2)) for h in range(rng.randint(1,3))])
    target=rng.randrange(15)
    cap=rng.randrange(21)
    rows=[(sum(r[1] for r in X),sum(r[2] for r in X)) for X in product(*G) if sum(r[0] for r in X)==target and sum(r[1] for r in X)<=cap]
    actual=combine(G,target,cap,w)
    if not rows:assert actual is None
    else:
        v,z=min(rows)
        assert actual==(v,sum(u==v for u,y in rows),z)
print(dict(w))
cost=[2,2,1]
weight=[1,3,1]
rows=[(sum(c*t for c,t in zip(cost,x)),sum(b*t for b,t in zip(weight,x)),x) for x in product([0,1],repeat=3) if x[0]+x[1]]
assert min(v for v,t,x in rows)==2 and min((v,x) for v,t,x in rows if t==2)==(3,(1,0,1))
