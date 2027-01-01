from progress import _bits
from input import *
from channels import Channels
from oblivious import private_pairs
from random import Random
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        base=Channels(d,teams,tuple(range(n)))
        sizes=[]
        for ch,tests in base.tests.items():
            pairs=private_pairs(d,tests)
            support=sum((1<<a)|(1<<b) for j,a,b in pairs)
            assert support.bit_count()==2*len(pairs)
            for j,a,b in pairs:
                t=next(t for t in tests if j==t.job)
                assert support&t.need==(1<<a)|(1<<b)
                assert support&t.direct==1<<a
                assert all(not d[i]&support for i in _bits(t.need&~support))
            sizes.append((sum(bool(private_pairs(d,[t])) for t in tests),len(pairs)))
        print(k,len(sizes),sum(a for a,b in sizes),max(a for a,b in sizes),max(b for a,b in sizes))
