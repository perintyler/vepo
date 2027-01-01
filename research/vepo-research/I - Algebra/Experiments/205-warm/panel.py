from input import *
from cutrank import family
from progress import _bits
from ports import Ports
p=Ports(d)
n=len(d)
from warm import Warm
from random import Random
rng=Random(205)
budget=250000
rows=1000000
pairs=4000000
print(TIP)
for blocks in [2,3,4,5,6,8]:
    a=sum(1<<i for i in range(n) if (i*blocks//n)%2==0)
    for s in (a,p.full^a):
        h=Warm(d,s,rows,pairs,budget)
        budget-=h.calls;rows-=h.rows;pairs-=len(h.keys)**2
        assert all(h.edges[i]>>j&1 for i in h.clique for j in h.clique if i!=j)
        assert all(h.colors[i]!=h.colors[j] for i,g in enumerate(h.edges) for j in _bits(g))
        print(blocks,len(h.keys),len(h.groups),len(h.clique),h.calls,flush=True)
        for _ in range(100):
            i,j=rng.randrange(len(h.keys)),rng.randrange(len(h.keys))
            if i!=j and not h.edges[i]>>j&1:continue
            y=h.intervals[i].require|h.intervals[j].require
            merged=h.merge(h.colors[i],h.colors[j],y)
            assert h.keys[h.resolve(merged,y)]==h.ports.union(h.keys[i],h.keys[j])
print(budget,rows,pairs)
