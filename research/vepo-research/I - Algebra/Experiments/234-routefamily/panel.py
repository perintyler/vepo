from input import *
from localplan import design
from routefamily import relax
from rechain import chain
from flexible import layers
from progress import _bits
from consider import insert,generators,contains
from channels import Channels
from onlinevotes import compile_stream
from random import Random
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        p,e=design(d,teams,range(n))
        q=insert(tuple(d),e)
        seq=tuple(i for w in layers(q,()) for i in _bits(w))
        r=chain(d,teams,seq)
        z=relax(d,teams,seq)
        assert contains(r.order,z.order) and contains(z.order,d)
        assert set(r.foreign)=={(i,j) for i,j in generators(z.order) if teams[i]!=teams[j]}
        cs=compile_stream(z.order,Channels(z.order,teams,seq))
        assert sum(len(cs.step(j)) for j in seq)==r.price
        ls=layers(z.order,())
        assert len(ls)==z.height
        acc=Plan()
        for i in (i for w in ls for i in _bits(w)):
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
        print(k,r.price,len(layers(r.order,())),z.height,sum((x^y).bit_count() for x,y in zip(r.order,d)),z.loss,z.states,z.options,z.exact,flush=True)
