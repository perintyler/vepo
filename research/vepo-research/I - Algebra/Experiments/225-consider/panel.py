from input import *
from antichain import Frontier
from stuck import solve
from flexible import layers
from consider import Maximal
from random import Random
from progress import _bits
from onlinevotes import compile_stream
from channels import Channels
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=solve(d,teams,range(n))
        orders=[s.order for s in Frontier(d,teams,range(n),z.price).states]
        try:
            m=Maximal(orders)
        except OverflowError:
            print(k,z.price,'cap',flush=True)
            continue
        points={}
        for s in m.orders:
            added=sum((a^b).bit_count() for a,b in zip(d,s))
            points[len(layers(s,[])),added]=s
        front=sorted(p for p in points if not any(a<=p[0] and b<=p[1] and (a,b)!=p for a,b in points))
        print(k,z.price,len(orders),len(m.orders),len(set(m.orders)-set(orders)),m.nodes,m.pairs,front,flush=True)
        for p in front:
            state=points[p]
            seq=[i for w in layers(state,[]) for i in _bits(w)]
            z0=compile_stream(d,Channels(d,teams,seq))
            assert sum(len(z0.step(i)) for i in seq)==z.price
            acc=Plan()
            for i in seq:
                acc=compose(acc,jobs[i])
                assert acc is not None
            assert acc==h.base.target
