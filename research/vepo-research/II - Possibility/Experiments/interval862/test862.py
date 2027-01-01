from interval862 import *
from itertools import product
from random import Random
rng=Random(862)
w=Budget()
hit=total=0
for _ in range(300):
    V=set(range(1,7))
    h={1,2,3,4}
    rows=set()
    for j in range(5):
        a,b=rng.sample(sorted(h),2)
        c=rng.choice([5,6])
        rows.add(tuple(i*rng.choice([1,-1]) for i in (a,b,c)))
    cost={i:rng.choice([-1,0,1]) for i in h}
    order=certify(rows,h,cost,w)
    if order is None:continue
    hit+=1
    for f in product([True,False],repeat=2):
        models=[dict(zip(range(1,7),s+f)) for s in product([True,False],repeat=4)]
        models=[s for s in models if valid(s,rows)]
        deg={sum(cost[i] for i in h if s[i]) for s in models}
        assert not deg or len(deg)==max(deg)-min(deg)+1
        for x,y in product(models,repeat=2):
            total+=1
            now=x.copy()
            for t in order:
                if y[abs(t)]==(t>0) and x[abs(t)]!=(t>0):
                    now[abs(t)]=t>0
                    assert valid(now,rows)
            assert now==y
assert certify([(1,-2),(-1,2)],{1,2},{1:1,2:1},w) is None
assert certify([(1,2,3)],{1,2,3},{1:1,2:1,3:1},w) is None
assert certify([],{1},{1:2},w) is None
print(hit,total)
