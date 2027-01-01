from coupled432 import *
from itertools import product
from random import Random
r=Random(432)
L=Work()
total=0
for n in range(1,6):
    words=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(12):
        a,b=[set(r.sample(words,r.randrange(min(5,len(words))+1))) for _ in range(2)]
        A,B=[Counter({s:r.randrange(1,50) for s in words if r.randrange(3)}) for _ in range(2)]
        t=Param(n,a,b,A,B,L)
        for u,v in [(10,6),(0,1),(1,1)]:
            q=local(t,u,v,L)
            check=[inf]*len(q)
            for x in subsets(t.opt):
                h=t.value(x^t.old)
                k=x.bit_count()
                check[k]=min(check[k],h[0][0]*u+h[-1][1]*v)
                total+=1
            assert check==q
p=join({3:1,7:1},{3:-1},1,1,L)
assert components(7,p)==(0,[7])
assert minpoly(7,p,L)==[0,0,0,1]
for _ in range(5):
    m=(1<<12)-1
    p={r.randint(1,m):r.randint(-5,5) for _ in range(20)}
    z=minpoly(m,p,L)
    oracle=[inf]*13
    for x in subsets(m):
        k=x.bit_count()
        oracle[k]=min(oracle[k],sum(v for y,v in p.items() if x&y==y))
    assert z==oracle
print(total,dict(L))
