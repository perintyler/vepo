from totalgate import context
from random import Random
rng=Random(294)
tests=0
for r in range(1,21):
    for trial in range(100):
        v=tuple(rng.choices(range(50),k=r))
        plan=context((*v,v[-1]))
        assert tuple(plan.worst-a for a in plan.charges())==v[:-1]
        assert plan.designated==v[-1]+sum(g.keys for g in plan.gates)
        for g in plan.gates:
            assert g.keys-1>max(v) and 2**g.width>plan.worst
            assert g.work+g.keys<=g.bits
            tests+=1
print('gates',tests)
for p in ((3,4,2,2),(2,5,3,2,2),(7,5,8,2,1,1)):
    plan=context(p)
    print(p,plan.worst,plan.designated,plan.charges(),sum(g.bits for g in plan.gates))
    for g in plan.gates:
        print(g.width,g.keys,g.work,g.bits)
