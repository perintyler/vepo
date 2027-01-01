from price429 import *
from itertools import product
from random import Random
r=Random(429)
L=Work()
count=0
for n in range(1,6):
    words=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(10):
        a,b=[set(r.sample(words,r.randrange(min(len(words),5)+1))) for _ in range(2)]
        A,B=[Counter({s:r.randint(1,20) for s in words if r.randrange(3)==0}) for _ in range(2)]
        t=Param(n,a,b,A,B,L)
        p={x:r.randint(-700,700) for x in bits(t.opt)}
        for j in range(2):
            q=priced(t,j,5,p,L)
            expected=[inf]*len(q)
            for y in subsets(t.opt):
                z=t.value(t.old^y)[-j][j]*5+pay(p,y)
                k=y.bit_count()
                expected[k]=min(expected[k],z)
                count+=1
            assert expected==q
print("charged",count,dict(L))
xs=[x for x in range(16) if x.bit_count()==2]
for _ in range(100):
    p={1<<i:r.randint(-5,5) for i in range(4)}
    a=min(2*(x not in (3,12))+pay(p,x) for x in xs)
    b=min(3*(x not in (5,10))-pay(p,x) for x in xs)
    assert a+b<=0 and all(x not in (3,12) or x not in (5,10) for x in xs)
print("obstruction",len(xs))
