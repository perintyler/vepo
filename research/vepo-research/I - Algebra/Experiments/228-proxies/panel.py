from input import *
from antichain import Frontier
from stuck import solve
from flexible import layers
from consider import Maximal,contains
from proxies import refine
from consider import insert
from random import Random
from progress import _bits
from onlinevotes import compile_stream
from channels import Channels
rng=Random(208)
n=len(d)
print(TIP)
budget=iter((5,23,5,26,14,18,21,7))
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=solve(d,teams,range(n))
        roots=Maximal([s.order for s in Frontier(d,teams,range(n),z.price).states]).orders
        c,calls,exact=refine(d,roots,next(budget))
        if c is None:print(k,"no incumbent",calls,exact,flush=True);continue
        state=insert(tuple(d),c.edges)
        assert state==c.order
        assert any(contains(state,q) for q in roots)
        print(k,z.price,c.support,c.added,calls,exact,len(layers(state,[])),c.edges,flush=True)
        seq=[i for w in layers(state,[]) for i in _bits(w)]
        z0=compile_stream(d,Channels(d,teams,seq))
        assert sum(len(z0.step(i)) for i in seq)==z.price
        acc=Plan()
        for i in seq:
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
