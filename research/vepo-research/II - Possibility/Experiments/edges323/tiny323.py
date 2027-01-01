from edges323 import *
from itertools import product
from random import Random
r=Random(323);w=Work()
for j in range(200):
    V=set(range(1,5+j%6));C=set()
    for _ in range(j%15):
        c=r.sample(sorted(V),r.randint(1,4))
        C.add(tuple(sorted(i*r.choice([1,-1])for i in c)))
    C=tuple(sorted(C))
    expected=sum(all(any(x[abs(i)-1]==(i>0)for i in c)for c in C)for x in product((False,True),repeat=len(V)))
    for t in [1,3,100]:
        G=graph322(V,C,t)
        for rev in (False,True):
            assert count323(V,C,t,r.sample(list(G),len(G)),rev,w)==expected
print("cases",200,w)
