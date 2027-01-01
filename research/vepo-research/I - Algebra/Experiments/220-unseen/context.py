from input import *
from returning import Pricing
from random import Random
from progress import _bits
rng=Random(208)
n=len(d)
for k in (2,4):
    teams=tuple(rng.randrange(k) for i in range(n))
    z=Pricing(d,teams,range(n))
    for ((a,r),j),(p,u,last) in z.possible.items():
        print(k,a,r,j,p,u,last)
        C=z.base.masks
        print('parents',[(v,teams[v]) for v in range(n) if v!=j and d[j]>>v&1 and not any(v!=w!=j and d[w]>>v&1 and d[j]>>w&1 for w in range(n))])
        for (b,s),items in z.base.tests.items():
            if r!=s:continue
            for t in items:
                if (any(d[v]>>p&1 for v in _bits(t.direct)) and not d[t.job]>>j&1) or t.job==j:
                    print(b,t.job,list(_bits(t.direct)),list(_bits(t.need&~(d[u]|d[last]))),list(_bits(t.need&~d[j])))
