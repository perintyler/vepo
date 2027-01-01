from work import account, Work
from verify_prices import history
from git_replay import TIP,Index,fold,snapshot
from guards import Plan,compose
from collections import Counter
from itertools import product
from random import Random
from pathlib import Path
from optima import recover
import json
jobs,edges,p=history()
n=len(jobs)
z=account(jobs)
g={(i,j):w for i,j,w in edges}
assert z.order==tuple(sorted(g))
assert {ij:w.roots for ij,w in z.splits.items() if w.roots}==g
print(TIP,n,p,z.base,len(z.splits))
print('residuals',[(ij,w) for ij,w in sorted(z.splits.items()) if w!=Work(w.roots,w.roots,0,w.roots,0)])
ref=fold([e for job in jobs for e in job],Counter())
final=snapshot(TIP)
def execute(x):
    idx,plan,roots=Index(),Plan(),0
    for phase in sorted(set(x)):
        b=fold([e for i,j in enumerate(jobs) if x[i]==phase for e in j],Counter())
        roots+=len(b.roots)
        assert idx.execute(b)
        plan=compose(plan,b)
    assert plan==ref and idx.files==final
    w=Work(roots,**idx.work)
    assert w==z.price(x)
    return w
assert z.base==Work(432,0,1612,425,1598)
for ij,w in z.splits.items():
    extra={(50,74):1,(55,74):6}.get(ij,0)
    assert w==Work(w.roots,w.roots,0,w.roots+extra,4*extra)
rng=Random(139)
xs=[[i*h//n for i in range(n)] for h in (1,2,3,4,8,n)]
for h in (3,4,5):
    for rep in range(3):
        x=[int(rng.random()<.09) for _ in range(n)]
        for i,j in z.order:x[j]=min(h-1,max(x[j],x[i]+(rng.random()<.04)))
        xs.append(x)
for x in xs:
    print(max(x)+1,execute(x),sorted(range(n),key=x.__getitem__)!=list(range(n)))
for h,name in [(3,'all3.json'),(4,'cert4.json')]:
    rows=[[abs(i*h//n-t) for t in range(h)] for i in range(n)]
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    r=recover(rows,edges,x,q,f)
    assert r.exact
    hist=Counter()
    for y in product(*r.domains):
        if r.accepts(y):
            w=execute(y)
            d=sum(c[t] for c,t in zip(rows,y))
            assert w==Work(p+r.price-d,r.price-d,1612,425+r.price-d,1598)
            hist[d]+=1
    print(h,r.price,sum(hist.values()),sorted(hist.items()))
