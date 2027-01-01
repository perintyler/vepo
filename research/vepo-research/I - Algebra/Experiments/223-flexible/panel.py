from input import *
from stuck import solve
from flexible import batches,requirements,sparse,layers
from progress import _bits
from channels import Channels
from onlinevotes import compile_stream
from random import Random
rng=Random(208)
n=len(d)
print(TIP,n,len(layers(d,[])),n*(n+1)//2-sum(x.bit_count() for x in d))
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=solve(d,teams,range(n))
        groups=batches(d,teams,z.order)
        assert len(groups)==z.price
        req=requirements(groups)
        depth=len(layers(d,req))
        free=sparse(d,req,limit=50000)
        bounded=sparse(d,req,height=depth,limit=50000)
        print(k,z.price,len(req),depth,free.added,len(layers(free.order,[])),bounded.added,free.visits,bounded.visits,flush=True)
        print('pairs',[(i,j) for j,row in enumerate(bounded.order) for i in _bits(row&~d[j])])
        for reverse in (False,True):
            seq=[i for w in layers(bounded.order,[]) for i in sorted(_bits(w),reverse=reverse)]
            c=compile_stream(d,Channels(d,teams,seq))
            assert sum(len(c.step(i)) for i in seq)==z.price
            acc=Plan()
            for i in seq:
                acc=compose(acc,jobs[i])
                assert acc is not None
            assert acc==h.base.target
