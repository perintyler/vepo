from union444 import *
from random import Random
r=Random(444)
L=Work()
for trial in range(100):
    n=r.randint(2,9)
    C=[]
    for k in range(r.randint(1,8)):
        v={i:r.randint(0,10) for i in range(n)}
        C.append((k,v,r.randint(1,max(1,sum(v.values())))))
    def ok(q):
        return all(sum(c[i] for i in q)>=v for k,c,v in C)
    z=min((x.bit_count() for x in range(1<<n) if ok([i for i in range(n) if (x>>i)&1])),default=n+1)
    for cap in range(n+1):
        sols=list(candidates(C,cap,L))
        assert bool(sols)==(z<=cap)
        assert all(len(q)<=cap and ok(q) for q in sols)
print(dict(L))
h=((0,4),(4,0))
data=[(({1:h},3,3),0)]
assert not cuts(data,L) and works(data,set(),L)==0 and works(data,{1},L) is None
