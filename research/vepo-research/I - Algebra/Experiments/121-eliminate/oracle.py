from collections import Counter
from itertools import product,combinations
from math import prod
from eliminate import solve,verify
from undo import History
from waves import schedule
from dataclasses import replace
C=Counter()
for n in range(6):
    pairs=list(combinations(range(n),2))
    for m in range(1<<len(pairs)):
        arcs=[e for i,e in enumerate(pairs) if m>>i&1]
        z=schedule(History(n,arcs+arcs[::3]),range(n),[])
        for h in (2,3):
            x=solve(z,h)
            values={a:sum(w for i,j,w in z.required if a[i]>=a[j])*2 for a in product(range(h),repeat=n)}
            best=min(values.values())
            winners={a for a,b in values.items() if b==best}
            assert x.worst==best and x.count==len(winners)
            assert tuple(v[0] for v in x.allowed) in winners
            C.update(instances=1,assignments=len(values))
            if n==5 and h==3:continue
            y=solve(z,h,menus=True)
            labels=[tuple(i for i in range(h) if k>>i&1) for k in range(1,1<<h)]
            volumes=Counter(prod(map(len,a)) for a in product(labels,repeat=n) if all(b in winners for b in product(*a)))
            assert (y.worst,y.volume,y.count)==(x.worst,max(volumes),volumes[max(volumes)])
            assert all(a in winners for a in product(*y.allowed))
            if n<=3 and y.tables:
                row=y.tables[0].rows[0]
                bad=replace(y.tables[0],rows=((row[0]+1,*row[1:]),)+y.tables[0].rows[1:])
                assert not verify(z,h,replace(y,tables=(bad,*y.tables[1:])),menus=True)
                C.update(corrupt=1)
            C.update(boxes=len(labels)**n,verified=1,loss=y.volume<len(winners))
print(C)
