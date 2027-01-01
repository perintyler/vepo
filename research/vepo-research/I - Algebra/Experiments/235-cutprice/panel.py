from input import *
from cutprice import optimize
from rechain import chain
from random import Random
rng=Random(208)
n=len(d)
print(TIP)
full=True
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        for b in (1,4,8,None):
            if not b and not full:continue
            try:o=optimize(d,teams,range(n),block=b)
            except OverflowError as err:
                print(k,b,"cap",err,flush=True)
                if not b:full=False
                continue
            z=chain(d,teams,o.order)
            assert z.price==o.price
            acc=Plan()
            for i in o.order:
                acc=compose(acc,jobs[i])
                assert acc is not None
            assert acc==h.base.target
            print(k,b,o.price,*o[2:],flush=True)
from consider import generators
for k in (2,4,8,16):
    edges={(i*k//n,j*k//n) for i,j in generators(tuple(d))}
    comp={0}
    for _ in range(k):
        comp.update(b for a,b in edges if a in comp)
        comp.update(a for a,b in edges if b in comp)
    print("connected",k,len(comp))
