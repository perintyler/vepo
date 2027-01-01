from input import *
from localplan import network, design
from rechain import chain
from flexible import layers
from progress import _bits
from consider import insert
from random import Random
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        p,e=design(d,teams,range(n))
        q=insert(tuple(d),e)
        seq=tuple(i for w in layers(q,()) for i in _bits(w))
        z=chain(d,teams,seq)
        assert all(not m&~v for m,v in zip(q,z.order))
        actors=network(z.order,teams,seq)
        price=x=0
        acc=Plan()
        for j in seq:
            for i in seq:
                assert actors[teams[i]].ready(i)==(not x>>i&1 and not z.order[i]&~(x|1<<i))
            acc=compose(acc,jobs[j])
            assert acc is not None
            for ch,mask in actors[teams[j]].complete(j).items():
                price+=1
                actors[ch[1]].receive(ch,mask)
            x|=1<<j
        assert acc==h.base.target and price==z.price<=p
        print(k,p,chain(d,teams,range(n)).price,price,
              len(layers(q,())),len(layers(z.order,())),
              sum((m^v).bit_count() for m,v in zip(q,z.order)),flush=True)
