from input import *
from fanout import Deadlines
from progress import _bits
from random import Random
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=Deadlines(d,teams,range(n))
        sets=[set() for i in range(n)]
        for (a,r),tests in z.tests.items():
            for t in tests:
                if z.masks[a].bit_count()<4:continue
                for x in _bits(t.direct):
                    if any(not (d[x]>>y|d[y]>>x)&1 for y in _bits(t.need&~t.direct)):
                        sets[t.job].add(a)
        print(k,sum(map(len,sets)),max(map(len,sets)),sum(len(a)>=2 for a in sets))
