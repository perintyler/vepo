from input import *
from rectangle import one
from flexible import layers
from consider import generators
from progress import _bits
from oneway import solve
n=len(d)
print(TIP)
baseline=len(layers(d,()))
print("height",baseline)
count=Counter()
caps=checks=ties=0
for s in range(1,n):
    t=[int(i>=s) for i in range(n)]
    z=one(d,t)
    p=solve(d,t)
    assert (z is None)==(len(p.records)>1)
    if z is None:continue
    checks+=z.checks
    levels=layers(z.order,())
    assert z.height==len(levels)
    rows={c&((1<<s)-1) for c in z.order[s:]}-{0}
    assert len(rows)==len(p.records)
    if not rows:continue
    count[z.height]+=1
    ties+=sum(j>=s>i for i,j in generators(z.order))>1
    if s in (1,31,62,93,124,155,186,217):
        acc=Plan()
        for j in (j for w in levels for j in _bits(w)):
            acc=compose(acc,jobs[j])
            assert acc is not None
        assert acc==h.base.target
        print(s,z.height,len(z.edges),z.checks,flush=True)
print(count,checks,ties)
