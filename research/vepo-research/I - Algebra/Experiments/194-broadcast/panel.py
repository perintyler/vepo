from input import *
from broadcast import longest,split,compact,Broadcast
from progress import Ideals
from random import Random
a=longest(d)
m,t=split(d,a)
print(TIP,len(a),t)
a,m,s=compact(d,a,m)
print(a,s)
z=Broadcast(d,a,m)
sizes=[tuple(len(p[1]) for p in row) for _,row in z.windows]
print(len(sizes),max(x for x,y in sizes),max(y for x,y in sizes),sum(x+y for x,y in sizes))
print(sizes)
ix=Ideals(d,(1<<len(d))-1)
rng=Random(194)
cover=set()
for _ in range(3000):
    x,y=[ix.unrank(rng.randrange(ix.size)) for _ in range(2)]
    i,j=z.encode(x),z.encode(y)
    cover.update((i[0],j[0]))
    assert z.decode(i)==x
    assert z.merge(i,j)==z.encode(x|y)
    assert z.merge(j,i)==z.encode(x|y)
print(ix.size,len(cover))
