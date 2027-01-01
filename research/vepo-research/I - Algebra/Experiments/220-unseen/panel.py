from input import *
from unseen import certify,Delegate,triples
from progress import _bits
from returning import Pricing
from delayed import Evidence
from random import Random
from checkplan import linearize
rng=Random(208)
n=len(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        cert=certify(d,teams,range(n))
        print(k,cert,flush=True)
        base=Pricing(d,teams,range(n))
        for ((a,r),j) in base.possible:
            t=next(t for t in base.base.tests[a,r] if t.job==j)
            for p,u,last in triples(t,base.base.masks[a],d,base.via):
                words=[(i,p) for i in _bits(t.direct) if i!=p]+[(i,last) for i in _bits(t.need) if i!=last]+[(u,last)]
                seq=linearize(d,(1<<n)-1,words)
                v=Pricing(d,teams,seq)
                assert ((a,r),j) in v.observed
                opt=sum(m.bit_count() for m in Evidence(d,teams,seq).schedule.values())
                z=Delegate(d,teams,seq)
                price=x=0
                for i in seq:
                    for h in range(n):
                        assert z.permits(h)==(not (x>>h&1) and not d[h]&~(x|1<<h))
                    price+=len(z.step(i))
                    x|=1<<i
                print(p,u,last,v.bounds(),opt,price,flush=True)
                assert v.bounds()[1]==opt==price
