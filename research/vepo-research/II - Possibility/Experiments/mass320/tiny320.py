from mass320 import *
from itertools import product
from random import Random
rng=Random(320)
w=Work()
for j in range(200):
    V=set(range(1,4+j%7))
    C=set()
    for _ in range(j%15):
        x,y,z=rng.sample(sorted(V),3)
        C.add(tuple(sorted(rng.choice([(-x,y),(-x,-y,z),(-x,y,z)]))))
    C=tuple(sorted(C))
    ans=sum(all(any(bits[abs(i)-1]==(i>0)for i in c)for c in C)for bits in product(range(2),repeat=len(V)))
    assert count(V,C,w)==count(*quotient(V,C,w),w)==ans
print("oracle",w)
for n in [10,100,1000]:
    V=set(range(1,2*n+1))
    C=tuple((-i,i+1)for i in range(1,2*n,2))
    assert count(V,C,Work())==3**n
    D=C+tuple((-j,-i)for i,j in C)
    assert count(V,D,Work())==2**n
print("controls")
