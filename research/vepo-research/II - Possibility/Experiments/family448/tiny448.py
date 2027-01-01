from compile448 import *
from random import Random
from itertools import product
r=Random(448)
g=Program()
L=Work()
count=0
for n in range(1,5):
    W=list(map(bytes,product(b'ab',repeat=n)))
    for _ in range(7):
        a,b=[set(r.sample(W,r.randrange(1+min(4,len(W))))) for j in range(2)]
        C={s:r.randrange(1,30) for s in W if r.randrange(3)==1}
        t=Dictionary(n,a,b,C,L)
        R=compile_length(t,g)
        for x in subsets(t.optional):
            d=t.fixed|x
            z,i=choose(t,R,d)
            assert (z,i)==t.choose(d)
            observed=0
            for s in map(bytes,product(b"ab\x00\xff",repeat=n)):
                hit,c=run(t,R,d,g,s)
                assert (hit,c)==t.lookup(d,i,s)
                observed+=C.get(s,0)*c
                count+=1
            assert observed==z
print(count,dict(L),dict(g.L))
t=Dictionary(2,set(),{b"aa",b"ba"},{},L)
R=compile_length(t,g)
assert run(t,R,t.new,g,b"ba")== (True,2)
