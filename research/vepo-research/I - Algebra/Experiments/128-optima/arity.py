from itertools import combinations,product
from collections import Counter
from curvature import pinned_split
C=Counter()
for k in range(1,6):
    n=2*k
    size,pins,pairs,base=pinned_split(n,list(combinations(range(n),2)))
    for x in product((0,1),repeat=n):
        a=(0,*x,1,*(2*v for v in x),*(1+v for v in x),2)
        assert all(a[i]<=a[j] for i,j in pairs)
        assert sum(a[i]!=a[j] for i,j in pairs)==base-sum(x)*(n-sum(x))
        assert (sum(x)==k)==(sum(x)<=k and len(x)-sum(x)<=k)
        C.update(bits=1)
for m in range(3,7):
    cols=range(2*m)
    blocks=[frozenset({i,i+1}) for i in range(0,2*m,2)]
    sets=set(blocks)|{p|{i} for p in blocks for i in cols}
    winners=[tuple(0 if i in s else tag for i in cols) for tag,s in enumerate(sets,1)]
    z=(0,)*(2*m)
    def regret(x):return sum(x[i]==x[i+1]==0 for i in range(0,2*m,2))
    assert all(regret(x)==1 for x in winners)
    assert regret(z)==m
    for i,j in combinations(cols,2):
        assert any(x[i]==x[j]==0 for x in winners)
        C.update(projections=1)
    C.update(winners=len(winners))
print(C)
