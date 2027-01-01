from expose import expose
from random import Random
from itertools import product
rng=Random(293)
n=0
for r in range(2,12):
    for j in range(100):
        point=tuple(rng.choices(range(32),k=r))
        plan=expose((*point,point[-1]))
        assert len(plan.gates)==r-1
        assert tuple(plan.worst-x for x in plan.charges())==point[:-1]
        assert all(g.key>max(point) and g.fallback>g.key+point[-1] and
                   2**g.width>plan.worst for g in plan.gates)
        assert plan.designated==sum(g.key for g in plan.gates)+point[-1]
        n+=1
print('contexts',n)
for v in ((3,4,2,2),(2,5,3,2,2),(7,5,8,2,1,1)):
    t=expose(v)
    print(v,t.worst,t.designated,t.charges(),[(g.width,g.key,g.fallback) for g in t.gates])
