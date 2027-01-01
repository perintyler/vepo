from direct327 import *
from random import Random
r=Random(327)
for j in range(300):
    V=set(range(1,5+j%6));C=[]
    for _ in range(j%20):
        c=r.sample(sorted(V),r.randint(1,4))
        C.append(tuple(sorted(i*r.choice([1,-1])for i in c)))
    if C:C.append(C[0])
    expected=sum(all(any(x[abs(i)-1]==(i>0)for i in c)for c in C)for x in product((False,True),repeat=len(V)))
    z,A,f=direct(V,C,r.sample(sorted(V),len(V)),Work())
    assert expected==z and len(A)==len(V)
print("cases",300)
