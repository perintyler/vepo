from dag446 import *
from itertools import product
from random import Random
r=Random(446)
L=Work()
g=Ordered()
count=0
for n in range(1,5):
    words=list(map(bytes,product(b'ab',repeat=n)))
    for _ in range(6):
        a,b=[set(r.sample(words,r.randint(0,min(3,len(words))))) for i in range(2)]
        A,B=[Counter({s:r.randint(1,20) for s in words if r.randrange(2)}) for i in range(2)]
        t=Param(n,a,b,A,B,L)
        prepare(t)
        for x in subsets(t.opt):
            d=t.fixed|x
            H=t.value(d)
            for pair in H:
                q=build(t,g,d,*train(H,pair))
                assert check(t,d,g,q)==pair
                for s in map(bytes,product(b"ab\x00\xff",repeat=n)):
                    assert g.test(q,s)[0]==bool(t.bits.get(s,0)&d)
                    count+=1
print(count,dict(g.L))
bad=g.add(0,[(97,g.add(0,[(97,1)]))])
try:g.prove(bad,2,{b"aa"})
except AssertionError:print("repetition rejected")
else:raise RuntimeError
