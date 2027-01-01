from input import *
from lanes import balance,Registers
from progress import Ideals
from random import Random
rng=Random(190)
d=h.base.index.down
for keep,k in [(h.base.index.keep,3),((1<<len(jobs))-1,5)]:
    ix=Ideals(d,keep)
    c,masks,counts=min((max(counts),masks,counts) for masks,counts in [balance(d,keep,k,p) for p in (0,0.125,0.33,0.7)])
    z=Registers(d,keep,masks)
    print(TIP,k,ix.size,counts,sum(map(len,z.tables)),flush=True)
    if k==3:
        for i in range(ix.size):
            v=ix.unrank(i)
            assert z.decode(z.encode(v))==v
    for _ in range(1000):
        x,y=[ix.unrank(rng.randrange(ix.size)) for _ in range(2)]
        assert z.merge(z.encode(x),z.encode(y))==z.encode(x|y)
