from proof317 import *
from random import Random
from itertools import product
rng=Random(317);w=Cost()
n=0
for j in range(100):
    m=rng.randrange(3,8);V=list(range(1,m+1))
    C=[]
    for _ in range(j%15):
        a,b,c=rng.sample(V,3)
        C.append(rng.choice([[-a,b],[-a,-b,c],[-a,b,c]]))
    G=horn(V,C,w)
    for assignment in product((0,1),repeat=m):
        if all(any(assignment[abs(x)-1]==(x>0)for x in c)for c in C):
            n+=1
            assert all(assignment[a-1]<=assignment[b-1]for a in G for b in G[a])
print(n,w)
