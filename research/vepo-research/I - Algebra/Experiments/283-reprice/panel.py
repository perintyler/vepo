import json
from pathlib import Path
from guardplan import GuardPlan,intersection,workflow
from stability import Region
from source import scripts,paths,target,TIP
from git_replay import Index
d=Path(__file__).parent.parent
old=json.loads((d/'277-atlas/report.json').read_text())
plan=GuardPlan(scripts,paths)
rows=plan.rows
print(TIP,len(scripts),len(rows),sum(r['routes'] for r in rows),flush=True)
a=Region(workflow(plan.compiled,paths,optimized=False),[r['cost'] for r in old])
b=Region(plan.spec,[r['cost'] for r in rows])
print('shared',intersection(a,b),flush=True)
count=0
for i,r in enumerate(rows):
    print(r['cost'],r['routes'],len(r['choices']),flush=True)
    for sign in (0,1):
        if count==64:break
        path,tree,cost=plan.execute({},i,[(n-1)*sign for u,v,n in r['choices']])
        reference=Index()
        for e in zip(path,path[1:]):reference.serial(scripts[e])
        assert tree==target==reference.files
        assert sum(reference.work.values())-sum(cost.values())==sum(plan.compiled.capacity[e] for e in zip(path,path[1:]))
        count+=1
print('executed',count)
