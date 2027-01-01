from input import *
from forced import capacity
from progress import _bits
m=[h.groups[i].bit_count() for i in F]
d=[sum(1<<j for j,y in enumerate(F) if h.base.index.down[x]>>y&1) for x in F]
c=capacity(m,d)
print(TIP,len(F),c.width,c.peak,c.steps,c.comparisons,flush=True)
for b in (13,14,15,16,20,24,32,48,64,96,128,192,256,384,432):
    t=max(i for i,(price,_) in enumerate(c.plans) if price<=1<<b)
    price,counts=c.plans[t]
    selected=sum(1<<i for j,k in zip(F,counts) for i in list(_bits(h.groups[j]))[:k])
    z=h.codec(selected)
    print(b,t,price,z.index.size==price,flush=True)
    assert price==z.index.size
    v=z.label(h.full,0)
    assert z.bypass(v)==selected
print('bits',*((price-1).bit_length() for price,_ in c.plans))
