from check593 import *
from caller_rewards import Synthesis
from reward589 import Rewards
from fractions import Fraction
from random import Random
rng=Random(593)
engine=Synthesis(seed)
tests=[Rewards(b.domain,b.terms) for b in engine.branches]
work=Work()
for k in range(60):
    selected=set(rng.sample(sorted(engine.domain),k%8))
    rewards={j:rng.randint(0,10000) for j in sorted(engine.domain)}
    score,loss,x,active,flag,flow=engine.optimize(rewards,selected)
    assert selected<=active
    branchvalues=[]
    for B,s in zip(engine.branches,tests):
        if not selected<=B.domain:continue
        result=sum(rewards[j]*p.a.total for j in s.a.free)
        for c in s.choices:
            work.charge('rows',len(c))
            needed=selected.intersection(set.union(set(),*(q for q,v in c)))
            result+=max(sum(rewards[j]*p.a.total for j in q)-v for q,v in c if needed<=q)
        branchvalues.append(result)
    assert (idx.loss-max(branchvalues))==score*p.a.total
    work.charge('visits',flow.arc_visits,20_000_000)
print('matched',k+1,dict(work))
