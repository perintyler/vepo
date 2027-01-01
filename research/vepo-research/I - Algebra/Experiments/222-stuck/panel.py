from input import *
from stuck import solve
from channels import Channels
from onlinevotes import compile_stream
from random import Random
from unseen import certify
rng=Random(208)
n=len(d)
print(TIP)
calls=0
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        assert certify(d,teams,range(n)) is not None
        z=solve(d,teams,range(n))
        calls+=z.work
        assert z.work<=200000
        base=Channels(d,teams,z.order)
        prices=[]
        for seq in (range(n),z.order):
            a=compile_stream(d,base)
            prices.append(sum(len(a.step(i)) for i in seq))
        assert prices[1]==z.price and prices[0]>=z.price>=z.graph_bound
        print(k,prices,z.graph_bound,z.splits,z.work,flush=True)
        acc=Plan()
        for i in z.order:
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
        print(z.order)
print('total',calls,sum(map(len,ops)))
