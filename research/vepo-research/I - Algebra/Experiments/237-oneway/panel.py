from input import *
from oneway import solve
from rechain import chain
from flexible import layers
from consider import generators
n=len(d)
print(TIP)
agg=Counter()
raw=chron=best=0
for s in range(1,n):
    t=[int(i>=s) for i in range(n)]
    z=solve(d,t)
    seq=z.producer+z.consumer
    r=chain(d,t,seq)
    c=chain(d,t,range(n))
    assert set(r.foreign)==set(z.records)
    raw+=sum(t[i]!=t[j] for i,j in generators(tuple(d)))
    chron+=c.price
    best+=r.price
    agg[r.price]+=1
    if s in (1,31,62,93,124,155,186,217,248):
        acc=Plan()
        for j in seq:
            acc=compose(acc,jobs[j])
            assert acc is not None
        assert acc==h.base.target
        print(s,c.price,r.price,len(layers(r.order,())),r.foreign,flush=True)
print(raw,chron,best,agg)
