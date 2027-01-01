from input import *
from frontiers import solve
from progress import Ideals
g=graph(F)
print(TIP,len(F),flush=True)
for args in [dict(total=True,budget=500000),dict()]:
    z=solve(g,**args)
    print(z.costs,z.width,z.steps,flush=True)
    left=sum(1<<j for i,j in enumerate(F) if z.left>>i&1)
    assert z.costs==tuple(Ideals(d,s).size for s in (left,h.base.index.keep^left))
from lanes import Registers
from random import Random
rng=Random(191)
print(len(z.curve),[(x,y) for x,y,_ in z.curve if x<=y<=256])
bits,a,b,w=min(((x-1).bit_length()+(y-1).bit_length(),x,y,w) for x,y,w in z.curve if x<=y<=256)
left=sum(1<<j for i,j in enumerate(F) if w>>i&1)
split=Registers(d,h.base.index.keep,[left,h.base.index.keep^left])
print(bits,a,b,w,sum(map(len,split.tables)))
index=h.base.index
for i in range(index.size):
    x=index.unrank(i)
    assert split.decode(split.encode(x))==x
    y=index.unrank(rng.randrange(index.size))
    assert split.merge(split.encode(x),split.encode(y))==split.encode(x|y)
