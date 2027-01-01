from input import *
from returning import Pricing
from random import Random
from progress import _bits
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    teams=tuple(rng.randrange(k) for i in range(n))
    z=Pricing(d,teams,range(n))
    for ((a,r),j),(p,u,last) in z.possible.items():
        print(k,a,r,j,p,u,last)
        t=next(t for t in z.base.tests[a,r] if t.job==j)
        print('cover',list(_bits(t.direct)),'need',t.need.bit_count())
        us=[i for i in _bits(z.base.masks[a]) if z.via[i]>>p&1 and not d[i]>>last&1]
        print('u',us)
        for i in us[:5]:
            b=[(v,teams[v]) for v in _bits(d[i]) if teams[v]!=a and d[v]>>p&1]
            print(i,b)
        print('inside',[(t.job,list(_bits(t.direct))) for t in z.base.tests[a,r] if t.job!=j and not t.need&~(d[u]|d[last]) and any(d[v]>>p&1 for v in _bits(t.direct))])
