from chain import writes
from verify_prices import history
from git_replay import TIP,Index,fold,snapshot
from guards import Plan,compose
from collections import Counter
from random import Random
jobs,edges,p=history()
n=len(jobs)
z=writes(jobs)
final=snapshot(TIP)
assert z.order==tuple(sorted((i,j) for i,j,w in edges))
assert z.final==len(final)
e={(i,j):w for i,j,w in edges}
g={(i,j):w for i,j,w in z.splits}
from splitguard import splitguard
print('deltas',[(i,j,e[i,j],w) for i,j,w in z.splits if w!=e[i,j]])
assert set(e)==set(g) and min(g.values())>0
for h in [3,4]:
    rows=[[abs(i*h//n-t) for t in range(h)] for i in range(n)]
    r=splitguard(rows,z.splits,5000)
    x=r.phases
    idx=Index()
    work=Counter()
    plan=Plan()
    total=0
    for t in range(h):
        b=fold([a for i,job in enumerate(jobs) if x[i]==t for a in job],work)
        assert idx.execute(b)
        plan=compose(plan,b)
        total+=len(b.roots)
    assert idx.files==final and plan==fold([a for job in jobs for a in job],Counter())
    assert idx.work['write']==z.price(x)
    delay=sum(c[a] for c,a in zip(rows,x))
    assert r.price+z.final==delay+z.price(x)
    print(h,r.price,r.visits,r.closures,delay,z.price(x),total,dict(idx.work),flush=True)
    print(''.join(map(str,x)),flush=True)
