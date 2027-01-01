from input import *
from grouping import optimize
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
        z=optimize(d,teams,range(n),24000)
        calls+=z.probes
        assert calls<=200000
        base=Channels(d,teams,z.order)
        prices=[]
        for seq in (range(n),z.order):
            a=compile_stream(d,base)
            prices.append(sum(len(a.step(i)) for i in seq))
        assert prices[1]==z.price and prices[0]>=z.price>=z.lower
        print(k,prices,z.lower,z.exact,z.probes,flush=True)
        acc=Plan()
        for i in z.order:
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
        print(z.order)
print('total',calls,sum(map(len,ops)))
