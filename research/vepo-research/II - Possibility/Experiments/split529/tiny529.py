from split529 import *
from random import Random
from itertools import product
rng=Random(529)
w=Work()
assert solve({1},[(1,2)],w)==2
assert solve({1},[(1,)],w)==1
for _ in range(600):
    n=rng.randint(1,8)
    V=list(range(1,n+1))
    C=[tuple(i*rng.choice([-1,1]) for i in rng.sample(V,rng.randint(1,min(4,n)))) for _ in range(rng.randrange(15))]
    Y=set(rng.sample(V,rng.randrange(n+1)))
    good={tuple(x[i-1] for i in sorted(Y)) for x in product([0,1],repeat=n) if all(any(x[abs(i)-1]==(i>0) for i in r) for r in C)}
    assert solve(Y,C,w)==len(good)
print(dict(w))
