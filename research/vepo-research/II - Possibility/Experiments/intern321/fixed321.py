from intern321 import *
from random import Random
from itertools import product
r=Random(321)
w=Work()
for j in range(250):
    n=4+j%6;V=set(range(1,n+1));C=set()
    for _ in range(j%19):
        a,b,c,d=r.sample(sorted(V),4)
        C.add(tuple(sorted(r.choice([(-a,b),(-a,-b,c),(-a,b,c),(-a,-b,c,d)]))))
    C=tuple(sorted(C))
    z=sum(all(any(X[abs(i)-1]==(i>0)for i in c)for c in C)for X in product(range(2),repeat=n))
    U,Q=quotient(V,C,w)
    while True:
        T,S=quotient(U,Q,w)
        if T==U:break
        U,Q=T,S
    R=reduce321(U,Q,w)
    assert z==count(V,C,w)==intern(U,Q,w)==intern(U,R,w)==intern(U,R,w,True)
print('oracle',250,w)
