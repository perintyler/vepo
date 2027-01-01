from incidence322 import *
from itertools import product
from random import Random
r=Random(322);n=0
for j in range(50):
    V=set(range(1,7))
    C=[tuple(x*r.choice([1,-1])for x in r.sample(sorted(V),3))for _ in range(j%6+1)]
    for X in product((0,1),repeat=6):
        bad=[all(X[abs(i)-1]!=(i>0)for i in c)for c in C]
        z=sum((-1)**sum(Y)for Y in product((0,1),repeat=len(C))if all(b or not y for b,y in zip(bad,Y)))
        assert z==int(not any(bad))
        n+=1
for k in (4,32):
    V=set(range(1,k+1));C=[tuple(V)]
    for t,expected in [(2,1),(100,k-1)]:
        assert max(order322(graph322(V,C,t),True,Work())[1])==expected
    assert max(order322(graph322(V,[(i,i+1)for i in range(1,k)],2),True,Work())[1])==1
print(n)
