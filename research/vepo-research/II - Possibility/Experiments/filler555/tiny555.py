from itertools import product
from random import Random
from fractions import Fraction
rng=Random(555)
checks=0
for _ in range(200):
    n=rng.randint(2,7)
    slopes=rng.sample(range(1,100),n)
    intercept=[rng.randint(-100,100) for _ in slopes]
    last=max(slopes)+1
    for k in range(16):
        c=[16*a+b*(2*k+1) for a,b in zip(intercept,slopes)]
        actual=min(sum(v*x for v,x in zip(c,bits)) for bits in product([0,1],repeat=n) if any(bits))
        assert actual==(sum(v for v in c if v<0) if min(c)<0 else min(c))
        if min(c)>0 and c.count(min(c))==1:
            j=c.index(min(c))
            assert slopes[j]<=last
            last=slopes[j]
        checks+=1
print(checks)
