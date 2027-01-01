from input import *
from isolates import allocate,packing
from lanes import Registers
from random import Random
from progress import Ideals
rng=Random(192)
g=graph(range(len(jobs)))
n=len(g)
total,witness=packing(g,3)
print(TIP,total,Counter(s.bit_count() for s in witness))
used=[0]*n
for clique in witness:
    for i in range(n):
        if clique>>i&1:
            rest=clique^(1<<i)
            assert not rest&~g[i] and not rest&used[i]
            used[i]|=rest
masks=allocate(g,8,[0,1,1,2])
z=Registers(d,(1<<n)-1,masks)
print([ix.size for ix in z.indices],sum(map(len,z.tables)),[s.bit_count() for s in masks])
ix=Ideals(d,(1<<n)-1)
for _ in range(1000):
    x,y=[ix.unrank(rng.randrange(ix.size)) for _ in range(2)]
    assert z.decode(z.encode(x))==x
    assert z.merge(z.encode(x),z.encode(y))==z.encode(x|y)
