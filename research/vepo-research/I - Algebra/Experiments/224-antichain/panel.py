from input import *
from stuck import solve
from antichain import Frontier
from flexible import layers,requirements
from progress import _bits
from channels import Channels
from onlinevotes import compile_stream
from random import Random
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=solve(d,teams,range(n))
        try:
            f=Frontier(d,teams,range(n),z.price)
        except OverflowError:
            print(k,z.price,'cap',flush=True)
            continue
        points={}
        for s in f.states:
            assert s.price==z.price
            for i,m in requirements(g for ch,g in s.merges):
                assert any(s.order[j]>>i&1 for j in _bits(m))
            points[len(layers(s.order,[])),s.added()]=s
        front=sorted(p for p in points if not any(a<=p[0] and b<=p[1] and (a,b)!=p for a,b in points))
        print(k,z.price,f.lower,f.calls,f.peak,len(f.states),front,flush=True)
        for p in front:
            state=points[p]
            seq=[i for m in layers(state.order,[]) for i in _bits(m)]
            z0=compile_stream(d,Channels(d,teams,seq))
            assert sum(len(z0.step(i)) for i in seq)==z.price
            acc=Plan()
            for i in seq:
                acc=compose(acc,jobs[i])
                assert acc is not None
            assert acc==h.base.target
            print('seq',p,seq)
            print('extra',p,state.extra)
