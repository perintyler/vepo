from input import *
from handoff import Problem
from progress import _bits
from consider import generators
from json import dumps,loads
from triangular import price
from flexible import layers
from collections import Counter
print(TIP)
hist=Counter()
work=Counter()
lower=upper=labels=0
for s in range(1,len(d)):
    spec=dict(jobs=len(d),producers=list(range(s)),precedence=generators(tuple(d)))
    p=Problem(**spec)
    bundle=loads(dumps(p.compile()))
    work.update(p.work)
    assert max(work.values())<=1000000
    z=p.check(bundle)
    assert price(z.order,p.first).worst==z.upper
    lower+=z.lower
    upper+=z.upper
    labels+=len(z.signals)
    hist[z.lower,z.upper,bundle['groups'] is None]+=1
    if s in (1,31,62,93,124,155,186,206,207,217,248):
        x=y=lab=changes=0
        acc=Plan()
        for j in (j for w in layers(z.order,()) for j in _bits(w)):
            assert z.ready(j,x if j<s else y,lab)
            if j<s:
                x|=1<<j
                m=z.label(x)
                changes+=lab!=m
                lab=m
            else:y|=1<<j
            acc=compose(acc,jobs[j])
            assert acc is not None
        assert acc==h.base.target and changes<=z.upper
        print(s,z.lower,z.upper,len(z.signals),changes,flush=True)
        if s==206:
            print('SAMPLE',dumps(spec))
            print('PROOF',dumps(bundle))
print(lower,upper,labels,hist,work)
