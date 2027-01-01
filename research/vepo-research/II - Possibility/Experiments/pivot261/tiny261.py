from derive261 import *
from random import Random
rng=Random(261)
w=Work()
ok=abstain=checked=0
for it in range(100):
    n=4
    S,L,R=(15,)*n,(3,1,7,7),(12,2,7,7)
    B=[((0,3),(1,2)),((0,12),(1,1))]
    for i,j in list(combinations(range(n),2))[1:]:
        B.extend(((i,1<<a),(j,1<<b))for a,b in product(range(4),repeat=2)if a and b and not rng.randrange(5))
    _,A=make([range(4)]*4,B)
    X,Y=([x for x in product(*map(indices,Q))if not violation(x,B)]for Q in [L,R])
    cross=[(x,y)for x,y in product(X,Y)if hamming(x,y)==2]
    assert cross
    price={v:rng.randrange(-2,3)for v in product(range(4),repeat=4)}
    cost=loss if it%2 else lambda a,b,u,v:price[a,b,u,v]
    pivot,cases,V,H=list(policies(L,R,A,w,cost))[-1]
    if not cases or not all(r for m,c,r,U in cases):
        abstain+=1
        continue
    ok+=1
    for x,y in product(X,Y):
        checked+=1
        vals=[]
        for m,c,r,U in cases:
            u,v=map(tuple,zip(*(V[i][r[i,a,b]]for i,(a,b)in enumerate(zip(x,y)))))
            assert (u,v)in cross
            vals.append(sum(c[i][a,b]for i,(a,b)in enumerate(zip(x,y))))
        assert min(vals)==min(sum(cost(*z)for z in zip(x,y,u,v))for u,v in cross)
print(ok,abstain,checked,w)
