from acceleration import accelerate
from stability import Region
from causality import CausalProgram as Program
from source import scripts,TIP,target
from pathlib import Path
from collections import Counter
import json
d=Path(__file__).parent.parent
s=json.loads((d/'264-portfolio/workflow.json').read_text())
points=[r['cost'] for r in json.loads((d/'277-atlas/report.json').read_text())]
r=Region(s,points)
plan=Program(scripts)
print("visits",plan.visits,sum(plan.baseline.values()),sum(plan.capacity.values()),flush=True)
assert r.prices.keys()==scripts.keys()
for v,row in enumerate(s['jobs']):
    for u,w,names in row:
        assert names==[p.decode() for p,a,b in scripts[u,v]]
        assert w==sum(2+(p.count(b'/')+1 if b is None else 0) if a else 1+2*(p.count(b'/')+1)
                      for p,a,b in scripts[u,v])
grants,stats=accelerate(r,plan.capacity)
print(TIP,len(scripts),sum(plan.capacity.values()),len(grants),stats)
print(sorted(grants.items()))
totals=Counter()
control=plan.bind({})
optimized=plan.bind(grants)
for (w,h,q),f in zip(r.points,r.parts):
    for sign in (0,1):
        word=f.select([(n-1)*sign for n in f.sizes])
        path=(-1,)+tuple(r.graph[3][v] for v in word[:-1])
        left,x=control.execute({},path)
        right,y=optimized.execute({},path)
        assert target==left==right and sum(x.values())==w
        assert sum(y.values())==w-stats['total']
        totals.update(x-y)
        times={}
        span=0
        for e in zip(path,path[1:]):
            complete=r.prices[e]-grants.get(e,0)+max((times.get(p,0) for p,_,_ in scripts[e]),default=0)
            span=max(span,complete)
            for p,_,_ in scripts[e]:times[p]=complete
        assert h-span==stats['total']
        print(w,h,q,sign,sum(y.values()),span,dict(x-y))
print(totals)
