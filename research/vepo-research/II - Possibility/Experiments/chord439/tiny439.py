from chord439 import *
from random import Random
r=Random(439)
for _ in range(100):
    P=[(r.randint(0,100),r.randint(0,100)) for i in range(20)]
    a,b=map(min,zip(*P))
    R=[(x-a,y-b) for x,y in P]
    lower=upper(R)[0]
    assert lower<=min(map(max,R))<=min(map(max,hull(R)))
    for i in range(20):
        true=min(x*(20-i)+y*i for x,y in R)
        assert true<=lower*20
p=[(0,4),(4,0),(3,3)]
assert min(map(max,p))==3 and min(map(max,hull(p)))==4
print("100 comparisons, unsupported witness reproduced")
