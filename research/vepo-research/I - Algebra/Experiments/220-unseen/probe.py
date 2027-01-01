from input import *
from progress import _bits
from returning import Pricing
from delayed import Evidence
from random import Random
from checkplan import linearize
rng=Random(208)
n=len(d)
for k in (2,4):
    teams=tuple(rng.randrange(k) for i in range(n))
    z=Pricing(d,teams,range(n))
    for ((a,r),j),(p,u,last) in z.possible.items():
        t=next(t for t in z.base.tests[a,r] if t.job==j)
        print(k,a,r,j,p,u,last)
        print('other C≤p?',list(_bits(t.direct&~d[p])))
        words=[(i,p) for i in _bits(t.direct) if i!=p]+[(i,last) for i in _bits(t.need) if i!=last]+[(u,last)]
        seq=linearize(d,(1<<n)-1,words)
        v=Pricing(d,teams,seq)
        e=Evidence(d,teams,seq)
        edge=e._edge(j,p,r)
        print('prices',v.bounds(),sum(x.bit_count() for x in e.schedule.values()),'edge',[(i,teams[i]) for i in _bits(edge or 0)])
        if k==4:
            print('down j',[(b,list(_bits(mask&d[j]))) for b,mask in z.base.masks.items() if b==3])
            print('down 143 extra',[(i,teams[i]) for i in _bits(d[u]&~d[j])])
            print('B->R',[(x.job,list(_bits(x.direct))) for x in z.base.tests.get((3,r),[])])
            print('A→R around',[(x.job,list(_bits(x.direct)),list(_bits(x.need&~t.need))) for x in z.base.tests[a,r] if x.need>>p&1 and x.need.bit_count()<=t.need.bit_count()+5])
