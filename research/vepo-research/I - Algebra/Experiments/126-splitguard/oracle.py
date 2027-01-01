from random import Random
from itertools import product, combinations
from collections import Counter
from splitguard import splitguard
rng=Random(126)
c=Counter()
for rep in range(1400):
    h=3+rep%2
    n=rng.randrange(1,8 if h==3 else 7)
    rows=[[rng.randrange(-7,8) for _ in range(h)] for _ in range(n)]
    edges=[(i,j,rng.randrange(8)) for i,j in combinations(range(n),2) if rng.randrange(3)==0]
    if edges and rep%5==0:edges.extend(edges[:1])
    def score(x):
        return sum(row[t] for row,t in zip(rows,x))+sum(w for i,j,w in edges if x[i]<x[j])
    def legal(x):return all(x[i]<=x[j] for i,j,w in edges)
    optimum=min(score(x) for x in product(range(h),repeat=n) if legal(x))
    z=splitguard(rows,edges)
    assert legal(z.phases) and z.root_bound<=optimum==z.price==score(z.phases)
    c.update(problems=1,labels=h**n,visits=z.visits,closures=z.closures,prunes=z.pruned,strict=z.root_bound<optimum)
print(c)
