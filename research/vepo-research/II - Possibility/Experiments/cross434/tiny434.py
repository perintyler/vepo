from force434 import *
from itertools import product
from random import Random
r=Random(434)
L=Work()
total=0
for n in range(1,6):
    words=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(8):
        a,b=[set(r.sample(words,r.randrange(min(5,len(words))+1))) for _ in range(2)]
        A,B=[Counter({s:r.randrange(1,50) for s in words if r.randrange(3)}) for _ in range(2)]
        t=Param(n,a,b,A,B,L)
        for bit in bits(t.opt):
            for i,j in product(range(2),repeat=2):
                f=paired(t,3,2,L,bit,i,j)
                v=[inf]*len(f)
                for x in subsets(t.opt^bit):
                    z=3*t.value(t.old^x^(bit*i))[0][0]+2*t.value(t.old^x^(bit*j))[-1][1]
                    k=x.bit_count()
                    v[k]=min(v[k],z)
                    total+=1
                assert f==v
        tags={x:1<<i for i,x in enumerate(bits(t.opt))}
        D=1<<len(tags)
        f=paired(t,3,2,L,D=D,tags=tags)
        v=[inf]*len(f)
        for x in subsets(t.opt):
            z=t.value(t.old^x)
            k=x.bit_count()
            v[k]=min(v[k],D*(3*z[0][0]+2*z[-1][1])+pay(tags,x))
        assert v==f
print(total,dict(L))
