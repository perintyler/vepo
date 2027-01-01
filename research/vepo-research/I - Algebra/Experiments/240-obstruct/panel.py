from input import *
from obstruct import optimize
from triangular import price
from progress import _bits
from flexible import layers
from consider import insert
from rectangle import one
print(TIP)
n=len(d)
height=len(layers(d,()))
total=0
sample=[1,31,62,93,124,155,186,217]
for s in sample:
    first=(1<<s)-1
    init=price(d,first)
    for k in range(1,init.worst+1):
        if total>=25000:break
        z,calls,exact=optimize(d,first,k,height=height,limit=min(1000,25000-total),feasible=True)
        total+=calls
        print(s,init.worst,k,calls,exact,z and z.loss,flush=True)
        if z:
            assert price(z.order,first).worst<=k
            assert insert(tuple(d),z.edges)==z.order
            assert len(layers(z.order,()))==height
            acc=Plan()
            for i in (i for w in layers(z.order,()) for i in _bits(w)):
                acc=compose(acc,jobs[i])
                assert acc is not None
            assert acc==h.base.target
            break
print("total",total)
counts=Counter()
gaps=[]
worst=spent=actual=0
for s in range(1,n):
    a=(1<<s)-1
    raw=price(d,a)
    bound=one(d,[int(i>=s) for i in range(n)])
    if not raw.worst:
        counts[0]+=1
        continue
    start=1 if bound and bound.height<=height else 2
    worst+=raw.worst
    for k in range(start,raw.worst+1):
        if total>=25000:
            gaps.append((s,k,'total'))
            break
        z,calls,exact=optimize(d,a,k,height=height,limit=min(1000,25000-total),feasible=True)
        total+=calls
        if not exact:
            gaps.append((s,k,'search'))
            break
        if z:
            assert price(z.order,a).worst==k
            assert insert(tuple(d),z.edges)==z.order
            assert len(layers(z.order,()))==height
            counts[k]+=1
            actual+=k
            spent+=z.loss
            print('proof',s,raw.worst,k,z.loss,calls,flush=True)
            break
    else:raise AssertionError
print('all',counts,total,worst,actual,spent,gaps)
