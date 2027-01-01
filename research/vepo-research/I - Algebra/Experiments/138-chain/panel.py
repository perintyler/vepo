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
print(TIP,n,p,z.final,len(e),len(g),len(g.keys()-e.keys()),len(e.keys()-g.keys()),Counter(g.values()))
print('negative',[(i,j,w) for i,j,w in z.splits if w<0][:12],sum(v<0 for v in g.values()))
print('total',sum(g.values()),sum(map(len,jobs)),z.price(range(n)))
ref=fold([a for j in jobs for a in j],Counter())
rng=Random(138)
xs=[[i*h//n for i in range(n)] for h in (1,2,3,4,6,8)]
for h in [3,4,5]:
    for rep in range(3):
        x=[int(rng.random()<0.09) for i in range(n)]
        for i,j in z.order:x[j]=min(h-1,max(x[j],x[i]+(rng.random()<.04)))
        xs.append(x)
for x in xs:
    cost=Counter()
    index=Index()
    plan=Plan()
    for phase in sorted(set(x)):
        block=fold([e for i,j in enumerate(jobs) if x[i]==phase for e in j],cost)
        assert index.execute(block)
        plan=compose(plan,block)
    assert plan==ref and index.files==final
    assert index.work['write']==z.price(x)
    print(max(x)+1,z.price(x),p+sum(w for i,j,w in edges if x[i]!=x[j]),sorted(range(n),key=x.__getitem__)!=list(range(n)))
