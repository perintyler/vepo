from itertools import product
from random import Random
from collections import Counter
from unary import energy,probe,detectable
C=Counter()
rng=Random(132)
for k in range(1,6):
    n=2*k+1
    cube=list(product((0,1),repeat=n))
    base={x for x in cube if sum(x[:-1]) in (k-1,k+1)}
    assert {x for x in cube if energy(x)==0}==base
    assert {probe(x) for x in base}=={-1}
    T=[x for x in cube if x[-1]==1 and sum(x[:-1])==k]
    for t in T:
        vals=[energy(x,t[:-1]) for x in cube]
        assert min(vals)==0
        assert {x for x,v in zip(cube,vals) if v==0}==base|{t}
        assert max(base|{t},key=probe)==t
        assert detectable([2*b-1 for b in t])==t[:-1]
        C.update(targets=1,evaluations=len(vals))
    if k<=3:
        weights=product((-1,0,1),repeat=n)
    else:
        weights=[tuple(rng.randrange(-6,7) for _ in range(n)) for _ in range(200)]
    for w in weights:
        def score(x):return sum(a*b for a,b in zip(w,x))
        best=max(map(score,base))
        flagged=[x[:-1] for x in T if score(x)>best]
        assert flagged==([] if detectable(w) is None else [detectable(w)])
        C.update(queries=1,exceptions=len(flagged))
print(C)
