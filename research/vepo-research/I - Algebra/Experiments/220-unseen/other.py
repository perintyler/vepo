from input import *
from progress import _bits
from returning import Pricing
from random import Random
rng=Random(208)
n=len(d)
for k in (2,4):
    teams=tuple(rng.randrange(k) for i in range(n))
    z=Pricing(d,teams,range(n))
s=z.base.masks[3]
print('late')
for v in [135,137,143,54,138]:
    print(v,[(x,teams[x]) for x in _bits(d[v]) if x>110 or x in [54,3]])
print('obligations',[(x.job,list(_bits(x.need&~d[137])),list(_bits(x.direct))) for x in z.base.tests[3,2] if x.job<200])
print('p descendants not ≥54',[(v,teams[v]) for v in range(n) if d[v]>>135&1 and not d[v]>>54&1])
print('A extras',[(i,list(_bits(d[i]&s&~d[137]))) for i in _bits(z.base.masks[1]) if not d[i]>>54&1 and d[i]&s&~d[137]])
print('D maximal',[(i) for i in _bits(d[138]&z.base.masks[1]) if not any(i!=y and d[y]>>i&1 for y in _bits(d[138]&z.base.masks[1]))])
print('B parents possibly overlap',[(t.job,list(_bits(t.direct))) for t in z.base.tests[3,2] if t.need&~(d[137]^(1<<137)) and not any(d[v]>>54&1 for v in _bits(t.direct))])
print('d predecessors extras',list(_bits(d[54]&s&~d[137])))
print('j predecessors extras',list(_bits(d[138]&s&~d[137])))
print('all possible triples')
for ((a,r),j) in z.possible:
    t=next(t for t in z.base.tests[a,r] if t.job==j)
    for p in _bits(t.direct):
        for i in _bits(z.base.masks[a]):
            if z.via[i]>>p&1:
                for last in _bits(t.need&~t.direct&~d[i]):
                    if not any(v!=last and d[v]>>last&1 for v in _bits(t.need)):print(p,i,last)
