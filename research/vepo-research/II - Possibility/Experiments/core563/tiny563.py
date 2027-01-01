from itertools import product
from random import Random
rng=Random(563)
tested=0
for _ in range(400):
    n=rng.randint(1,9)
    U=[rng.randint(-10,10) for _ in range(n)]
    masks=list(product([0,1],repeat=n))
    base=rng.choice(masks)
    V=rng.randrange(20)
    allowed=lambda m:sum(a*(b-x) for a,b,x in zip(U,m,base))<=V
    optimum=[m for m in masks if allowed(m)]
    for j in range(n):
        outside=sum(min(0,v*(1-2*base[k])) for k,v in enumerate(U) if k!=j)
        low=outside+U[j]*(1-2*base[j])
        assert (low>V)==all(m[j]==base[j] for m in optimum)
        tested+=1
assert 8-7<=1<8
independent=min(x-y for x,y in product([0,1],repeat=2))
actual=min(x-y for x,y in product([0,1],repeat=2) if x==y)
assert independent==-1 and actual==0
print(tested)
