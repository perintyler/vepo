from input import *
from maxport import two
from triangular import price
from progress import _bits
from flexible import layers
from consider import insert
from rectangle import one
from obstruct import optimize
print(TIP)
n=len(d)
height=len(layers(d,()))
total=checks=0
hard=[37,146,147,148,*range(203,210)]
counts=Counter()
for s in hard:
    first=(1<<s)-1
    z=two(d,first,height,limit=min(1000,25000-total),budget=1000000-checks-1)
    checks+=z.checks
    total+=z.states
    print(s,z.states,z.checks,z.exact,z.jumps,flush=True)
    if z.jumps is not None:
        q=insert(tuple(d),z.jumps)
        assert price(q,first).worst==2 and len(layers(q,()))==height
        acc=Plan()
        for i in (i for w in layers(q,()) for i in _bits(w)):
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
    if total>=25000 or checks>=999999:break
print(total,checks)
unknown=[]
baseline=combined=0
for s in range(1,n):
    first=(1<<s)-1
    baseline+=price(d,first).worst
    single=one(d,[int(i>=s) for i in range(n)])
    q=None
    if single and single.height<=height:
        q=single.order
        k=int(bool(any(x&first for x in d[s:])))
    else:
        z=two(d,first,height,limit=min(1000,25000-total),budget=1000000-checks-1)
        checks+=z.checks
        total+=z.states
        if not z.exact:
            unknown.append((s,2))
            continue
        if z.jumps is not None:
            q=insert(tuple(d),z.jumps)
            k=2
        else:
            for k in range(3,10):
                result,calls,ok=optimize(d,first,k,height=height,limit=min(1000,25000-total),feasible=True)
                total+=calls
                if not ok:
                    unknown.append((s,k))
                    break
                if result:
                    q=result.order
                    break
    if q is None:continue
    assert price(q,first).worst==k
    assert len(layers(q,()))==height
    if s in hard:
        acc=Plan()
        for i in (i for w in layers(q,()) for i in _bits(w)):
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
    counts[k]+=1
    combined+=k
    print('case',s,k,total,checks,flush=True)
    if total>=25000 or checks>=999999:break
print(total,checks,counts,baseline,combined,unknown)
from maxport import decide
pending=[]
for s,k0 in unknown:
    first=(1<<s)-1
    for k in range(k0,5):
        z=decide(d,first,height,k,limit=min(1000,25000-total),budget=1000000-checks-1)
        checks+=z.checks
        total+=z.states
        print('project',s,k,z,flush=True)
        if not z.exact:
            pending.append(s)
            break
        if z.jumps is None:continue
        q=insert(tuple(d),z.jumps)
        assert price(q,first).worst==k and len(layers(q,()))==height
        acc=Plan()
        for i in (i for w in layers(q,()) for i in _bits(w)):
            acc=compose(acc,jobs[i])
            assert acc is not None
        assert acc==h.base.target
        counts[k]+=1
        combined+=k
        break
    else:pending.append(s)
print(total,checks,counts,baseline,combined,pending,sum(counts.values()))
