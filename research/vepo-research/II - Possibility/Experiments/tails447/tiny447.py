from tails447 import *
from random import Random
r=Random(447)
for _ in range(100):
    names=[bytes(r.randrange(8) for _ in range(r.randint(1,10))) for i in range(40)]
    buf,ix=pool(names)
    assert all(buf[ix[s]:ix[s]+len(s)]==s for s in names)
g=Ordered()
v=g.add(1,[(97,1)])
u=g.add(0,[(97,v),(98,v)])
packed,direct=pack(g,{(0,2):(u,u)},[b"aa",b"ba"])
assert len(packed['t'][1])==1
for c in range(256):
    for b in range(256):
        assert g.test(u,bytes([c,b]))==(c in [97,98] and b==97,1+(c in [97,98]))
print("checked",65536)
