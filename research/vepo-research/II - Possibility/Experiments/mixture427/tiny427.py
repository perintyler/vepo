from param427 import *
from spelling_cost import Dictionary
from itertools import product
from random import Random
r=Random(427)
L=Work()
total=0
for n in range(1,6):
    p=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(8):
        a,b=[set(r.sample(p,r.randrange(min(len(p),4)+1))) for _ in range(2)]
        A,B=[Counter({s:r.randrange(1,5) for s in p if r.randrange(2)}) for _ in range(2)]
        t=Param(n,a,b,A,B,L)
        for i,j in [(0,1),(3,1),(1,1),(2,7),(1,0)]:
            c=Counter({s:v for s in p if (v:=i*A[s]+j*B[s])})
            d=Dictionary(n,a,b,c,L)
            for u in subsets(t.opt):
                q=t.fixed|u
                v=d.encode(s for s,x in t.bits.items() if q&x)
                H=t.value(q)
                assert evaluate(H,i,j)==d.replay(v)
                total+=1
print("scalar",total,dict(L))
assert hull([(0,4),(4,0),(1,1)])==((0,4),(1,1),(4,0))
h=Z
for i in range(1,201):
    g=hull([(0,1),(i,0)])
    h=plus(h,g)
assert len(h)==201
for u in range(1,300):
    assert evaluate(h,1,u)==sum(min(u,i) for i in range(1,201))
print("linear",len(h))
