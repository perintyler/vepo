from contract325 import *
from random import Random
r=Random(325)
for j in range(200):
    V=set(range(1,5+j%6));C=set()
    for _ in range(j%15):
        c=r.sample(sorted(V),r.randint(2,4))
        C.add(tuple(sorted(i*r.choice([1,-1])for i in c)))
    C=tuple(sorted(C))
    expected=sum(all(any(x[abs(i)-1]==(i>0)for i in c)for c in C)for x in product((False,True),repeat=len(V)))
    plan={():min(support(C))}if C else {}
    for t in [1,3,100]:
        total=0
        for path,n,R in leaves(V,C,plan,Work()):
            U=support(R)
            G=graph322(U,R,t)
            order=r.sample(list(G),len(G))
            z=dense(R,t,order,Work())
            assert z==count323(U,R,t,order,False,Work())
            total+=z<<(len(V)-len(U)-n)
        assert total==expected
print("cases",200)
