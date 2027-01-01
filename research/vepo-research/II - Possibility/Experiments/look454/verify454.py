from look454 import *
from probe405 import learn,walk
from itertools import product
from collections import Counter
r=Random(454)
L=Work()
count=0
for n in range(1,6):
    p=list(map(bytes,product(b'ab',repeat=n)))
    for _ in range(8):
        a,b=[set(r.sample(p,r.randrange(1+min(len(p),4)))) for _ in range(2)]
        c={s:r.randrange(1,20) for s in p if r.randrange(2)}
        t=Dictionary(n,a,b,c,L)
        R=Horizon(t,L).curves()
        for x in subsets(t.optional):
            d=x|t.fixed
            v=gap(t,R,d,L)
            assert 0<=v<=max(ceiling(R))
            if d:
                tree=learn(tuple(s for s in t.words if t.index[s]&d),c,2,Counter())
                assert t.choose(d)[0]+v==sum(w*walk(tree,s)[0] for s,w in c.items())
            count+=1
print(count,dict(L))
