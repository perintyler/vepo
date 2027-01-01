from handoff import Problem
from itertools import product,permutations
from progress import _bits
from collections import Counter
from json import dumps,loads
from triangular import price
cases=checks=streams=0
hist=Counter()
for a,b in product(range(1,4),repeat=2):
    for c in product(range(1<<a),repeat=b):
        p=Problem(a+b,list(range(a)),[(i,a+j) for j,w in enumerate(c) for i in _bits(w)])
        bundle=loads(dumps(p.compile()))
        z=p.check(bundle)
        q=z.order
        assert z.lower<=price(q,p.first).worst==z.upper
        hist[z.lower==z.upper,bundle['groups'] is None]+=1
        cases+=1
        for order in permutations(range(a)):
            x=0
            labels=[0]
            for t in range(a+1):
                if t:
                    j=order[t-1]
                    assert z.ready(j,x,0)
                    x|=1<<j
                    labels.append(z.label(x))
                for j in range(a,a+b):
                    for lab in set(labels):
                        ok=not q[j]&~(x|1<<j)
                        ready=z.ready(j,0,lab)
                        assert not ready or ok
                        if lab==labels[-1]:assert ready==ok
                        checks+=1
            assert len(set(labels))-1<=z.upper
            streams+=1
print(cases,checks,streams,hist)
