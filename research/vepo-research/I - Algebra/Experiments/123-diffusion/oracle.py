from itertools import product,combinations
from collections import Counter
from waves import schedule
from undo import History
from minibucket import optimize
from backbone import freedom
C=Counter()
for n in range(6):
    edges=list(combinations(range(n),2))
    for k in range(1<<len(edges)):
        atoms=[e for j,e in enumerate(edges) if k>>j&1]
        z=schedule(History(n,atoms+atoms[::3]),range(n),[])
        for h in ((2,3) if n<5 else (2,)):
            old=freedom(z,h)
            assignments=list(product(range(h),repeat=n))
            opt=[t for t in assignments if sum(2*w for i,j,w in z.required if t[i]>=t[j])==old.cost]
            for arity in (2,3):
                r=optimize(z,h,arity=arity)
                assert r.lower_bound<=old.cost and (r.worst,r.count,r.volume,r.menus)==(old.cost,old.count,old.volume,old.menus)
                assert all(t in opt for t in product(*r.allowed))
                assert {tuple(t[i] for i in r.core) for t in opt}==set(r.survivors)
                C.update(instances=1,split=bool(r.core),gap=r.lower_bound<r.worst,enumerated=len(assignments))
print(C)
