from itertools import product,combinations
from collections import Counter
from batched import resolve
C=Counter()
for dims in [(1,)*n for n in range(6)]+[(1,2,1),(2,2),(2,1,2),(2,1,1,1)]:
    pairs=[(a,b) for a,b in combinations([(i,k) for i,n in enumerate(dims) for k in range(n)],2) if a[0]!=b[0]]
    for flags in product((0,1),repeat=len(pairs)):
        edges=set(t for t,v in zip(pairs,flags) if v)
        def test(row):return all(e not in edges for e in combinations(sorted(row),2))
        result=resolve(dims,test)
        groups=[{i} for i in range(len(dims))]
        for (i,a),(j,b) in edges:
            x=next(s for s in groups if i in s)
            y=next(s for s in groups if j in s)
            if x!=y:
                groups.remove(y)
                x.update(y)
        assert sorted(tuple(sorted(g)) for g in groups)==list(result.components)
        assert result.failures==len(dims)-len(groups)
        C.update(graphs=1,calls=result.calls)
print(C)
for sizes,kind in [([12,12],'empty'),([1]*32,'empty'),([1]*32,'matching'),([1]*32,'complete')]:
    def test(batch):
        return all(kind=='empty' or (kind=='matching' and x//2!=y//2) for (x,_),(y,_) in combinations(batch,2))
    r=resolve(sizes,test)
    print(len(sizes),kind,r.calls,r.passes,r.failures,r.peak_product,len(r.components))
