from itertools import combinations,product
from random import Random
from collections import Counter
from teams import _span
rng=Random(132)
C=Counter()
for rep in range(300):
    n=rng.randrange(2,7)
    pairs=[(i,j,rng.randrange(-2,3)) for i,j in combinations(range(n),2)]
    unary=[rng.randrange(-2,3) for _ in range(n)]
    vals={x:sum(v*a for v,a in zip(unary,x))+sum(w*x[i]*x[j] for i,j,w in pairs)
          for x in product(range(2),repeat=n)}
    best=min(vals.values())
    W={x for x,v in vals.items() if v==best}
    sample=set()
    def choose(scores):
        x=max(W,key=lambda x:sum(r[t] for r,t in zip(scores,x)))
        sample.add(x)
        return x
    _span([2]*n,choose)
    for mask in range(1,1<<(n-1)):
        def a(x):return tuple(t for i,t in enumerate(x) if mask>>i&1)
        def b(x):return tuple(t for i,t in enumerate(x) if not mask>>i&1)
        answer=len(set(map(a,W)))*len(set(map(b,W)))==len(W)
        def hit(x,y):
            row=tuple(t if mask>>i&1 else y[i] for i,t in enumerate(x))
            C.update(tests=1)
            return choose_member([[int(k==t) for k in range(2)] for t in row])==row
        def choose_member(scores):
            return max(W,key=lambda x:sum(r[t] for r,t in zip(scores,x)))
        assert answer==all(hit(x,y) for x,y in product(sample,repeat=2))
        C.update(splits=1,independent=answer)
print(C)
