from input import *
from broadcast import longest,split,compact,Broadcast
a=longest(d)
m,t=split(d,a)
from prefixes import optimize, improve, Prefixes
from progress import Ideals
from random import Random
from separators import choose,components
m,z,flips=improve(d,a,m)
from separators import Independent
print(TIP)
for width in range(4,7):
    v,b,s,q=choose(d,a,m,minimum=1<<(20-width))
    print(width,v,len(b)+1,q)
z=Independent(d,b,s,20,6)
assert z.volume==v
blocks=components(d,z.codec.public)
print(b,Counter(i.bit_count() for i in blocks))
print(Counter(i for i,j in z.tags))
valid=0
for i,(lo,parts) in enumerate(z.codec.windows):
    for x,vx in enumerate(parts[0][1]):
        for y,vy in enumerate(parts[1][1]):
            word=z.pack(i,x,y)
            assert z.unpack(word)==(i,x,y)
            assert z.decode(word)==lo|vx|vy
            valid+=1
ix=Ideals(d,(1<<len(d))-1)
assert valid==ix.size
print(valid)
rng=Random(196)
for _ in range(2000):
    x,y=[ix.unrank(rng.randrange(ix.size)) for _ in range(2)]
    assert z.decode(z.encode(x))==x
    assert z.merge(z.encode(x),z.encode(y))==z.encode(x|y)
