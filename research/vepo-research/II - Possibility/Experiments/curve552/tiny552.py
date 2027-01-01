from sweep552 import *
from random import Random
rng=Random(552)
w=Work()
for trial in range(400):
    n=rng.randint(1,8)
    cost=[(rng.randint(-30,10),rng.randint(1,20)) for _ in range(n)]
    forbidden=[]
    for i in range(rng.randrange(15)):
        s=rng.randint(1,(1<<n)-1)
        v=rng.randint(1,(1<<n)-1)&s
        if v:forbidden.append((s,v))
    def oracle(z):
        for s,m in forbidden:
            if z&s==m:return frozenset(i for i in range(n) if s>>i&1)
        return {}
    curve,Q=sweep(cost,oracle,w)
    lines=[(sum(a for i,(a,b) in enumerate(cost) if z>>i&1),sum(b for i,(a,b) in enumerate(cost) if z>>i&1),z) for z in range(1<<n) if oracle(z)=={}]
    for k,(t,a,b,z) in enumerate(curve):
        assert (a,b,z) in lines
        assert a+t*b==min(x+t*y for x,y,h in lines)
        if k+1<len(curve):
            t=curve[k+1][0]
            assert a+t*b==min(x+t*y for x,y,h in lines)
        else:assert b==0
print(dict(w))
