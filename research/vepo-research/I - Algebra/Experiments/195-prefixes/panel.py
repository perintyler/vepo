from input import *
from broadcast import longest,split,compact,Broadcast
a=longest(d)
m,t=split(d,a)
from prefixes import optimize, improve, Prefixes
from progress import Ideals
from random import Random
print(TIP,t,optimize(d,a,m)[0])
m,z,flips=improve(d,a,m)
ix=Ideals(d,(1<<len(d))-1)
print(z,flips,ix.size)
assert z[0]==ix.size
raw=Broadcast(d,a,m)
for lo,parts in raw.windows:
    x,y=[p[0] for p in parts]
    assert all(not d[i]&x for i in range(len(d)) if y>>i&1)
    assert all(not d[i]&y for i in range(len(d)) if x>>i&1)
v,b,s,q=optimize(d,a,m)
p=Prefixes(d,b,s)
print(v,b,q,p.width)
assert p.volume==v and p.width==20
print(Counter(p.width-u-w for u,w in p.widths))
valid=0
for i,(_,parts) in enumerate(p.codec.windows):
    for x in range(len(parts[0][1])):
        for y in range(len(parts[1][1])):
            assert p.unpack(p.pack(i,x,y))==(i,x,y)
            valid+=1
print(valid)
rng=Random(195)
for _ in range(2000):
    x,y=[ix.unrank(rng.randrange(ix.size)) for _ in range(2)]
    assert p.decode(p.encode(x))==x
    assert p.merge(p.encode(x),p.encode(y))==p.encode(x|y)
