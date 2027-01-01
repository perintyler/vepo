from input import *
from antichain import Frontier
from stuck import solve
from flexible import layers
from consider import Maximal,contains
from controlset import minimum,impose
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
        roots=Maximal([s.order for s in Frontier(d,teams,range(n),z.price).states]).orders
        c=minimum(d,roots)
        state=impose(d,c.word)
        assert any(contains(state,q) for q in roots)
        print(k,z.price,c.direct,len(c.word),c.calls,c.exact,len(layers(state,[])),sum((a^b).bit_count() for a,b in zip(state,d)),c.word,flush=True)
        seq=[i for w in layers(state,[]) for i in _bits(w)]
        z0=compile_stream(d,Channels(d,teams,seq))
        assert sum(len(z0.step(i)) for i in seq)==z.price
        acc=Plan()
        for i in seq:
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
