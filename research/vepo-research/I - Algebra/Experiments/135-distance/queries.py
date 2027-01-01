from distance import instance,bound
from collections import Counter
from random import Random
rng=Random(135)
C=Counter()
for p,reps in [(2,250),(3,4)]:
    m=4*p-2
    model=instance(m,2*p)
    W=range(1<<m)
    T=[x for x in W if x.bit_count()==2*p-1]
    diff=[x for x in W if x.bit_count()==2*p]
    assert len(T)==bound(p)[0]
    for _ in range(reps):
        def side():
            weights=rng.choices(range(-20,21),k=len(model.features))
            return [sum(w for mask,w in zip(model.features,weights) if x&mask==mask) for x in W]
        u,v=side(),side()
        best=max(u[a]+v[a^d] for a in W for d in diff)
        hits=[t for t in T if u[t]+v[t]>best]
        assert len(hits)<=bound(p)[1]
        for t in hits:
            for s in hits:
                assert (t^s).bit_count()!=2*p
                assert (1-pow(((t&s).bit_count()-(2*p-1))%p,p-1,p))%p==int(t==s)
        C.update(queries=1,hits=len(hits))
    # Every target is exposed by coordinate match. A single quadratic
    # query -(a xor b) summed across positions exposes all targets.
    assert all((t^t).bit_count()<2*p for t in T)
    print(p,len(T),len(diff)*len(W),bound(p)[1])
print(C)
