from input import *
from notices import obligations,charges,optimize,completed
from propagation import events
from ports import Ports
n=len(d)
f=(1<<n)-1
p=Ports(d)
cnt=events(d,range(n))
from random import Random
rng=Random(207)
print(TIP)
for bands in (2,3,4,5,6,8,0,-1):
    a=sum(1<<i for i in range(n) if (i*bands//n)%2==0)
    if bands==0:a=rng.getrandbits(n)
    if bands==-1:a=sum(1<<i for i in range(n) if (i*8//n%2==0)^(rng.randrange(8)==0))
    sides=(a,f^a)
    req=[obligations(d,s) for s in sides]
    all_edges=[x for r in req for x in r.values()]
    current=len(charges(range(n),all_edges))
    opt=optimize(d,all_edges)
    low=sum(optimize(d,r.values()).notices for r in req)
    assert len(charges(opt.order,all_edges))==opt.notices
    position=0
    seen=set()
    plan=Plan()
    for i in opt.order:
        assert not d[i]&~(position|(1<<i))
        plan=compose(plan,jobs[i])
        side=int(not a>>i&1)
        if completed(req[side],position)!=completed(req[side],position|(1<<i)):seen.add(i)
        position|=1<<i
    assert plan==h.base.target and position==f and len(seen)==opt.notices
    crossing=sum((g & (a if not a>>i&1 else f^a)).bit_count() for i,g in enumerate(p.parents))
    print(bands,crossing,sum(cnt(s) for s in sides),current,low,opt.notices,opt.support,opt.states,opt.transitions,flush=True)
