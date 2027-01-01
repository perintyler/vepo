from collections import Counter
from itertools import product
from random import Random
from reads import Source
from streaks import run
rng=Random(159)
units=0
stats=Counter()
def verify(bits,t,budget,r):
    global units
    n=len(bits)
    units+=100*n
    assert units<=4800000
    ss=tuple(Source("f"*64,"p%d.py"%i) for i in range(n))
    seen=set()
    def inspect(delta,names):
        assert delta=="f"*64 and len(names)<=64 and not seen.intersection(names)
        seen.update(names)
        return {name:bits[int(name[1:-3])] for name in names}
    y=run(ss,t,budget,r,inspect=inspect)
    assert len(seen)==n and len(y.probes)<=r and sum(map(len,y.probes))<=budget
    z=[]
    last=0
    for i,flag in enumerate(bits,1):
        if not flag:last=i
        z.append(i-last)
    assert tuple(z)==y.streaks
    feasible=max(z[:-1],default=0)<t
    if y.split:
        assert len(y.waves)<=t
        assert all(not bits[j-1] for j in y.split.cuts)
        stats["verified"]+=1
    elif feasible:
        assert budget<n-1
        stats["budget fallback"]+=1
    else:stats["infeasible"]+=1
for n in range(1,8):
    for x in product([False,True],repeat=n):
        for t in range(1,n+1):
            for b in sorted({0,n//2,n-1}):
                for r in (1,4):verify(x,t,b,r)
print(stats,units)
for n in [17,64,261,512]:
    for _ in range(5):
        x=tuple(bool(rng.randrange(2)) for _ in range(n))
        t=rng.randrange(1,25) if n>24 else 5
        for b in [n//4,n-1]:
            verify(x,t,b,3)
print(stats,units)
