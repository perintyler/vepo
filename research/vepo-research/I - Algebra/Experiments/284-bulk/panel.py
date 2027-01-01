from bulk import Bulk
from git_replay import fold
from source import scripts,base,target,paths,TIP
from oracle import load,comparable
from collections import Counter
from guards import prefixes
plan=Bulk.compile(scripts)
counts={-1:1}
for j,ps in enumerate(base):
    counts[j]=sum(counts[i] for i in ps)
route=[]
v=len(base)-1
while v>=0:
    u=base[v][0]
    route.append((u,v))
    v=u
edits=[edit for edge in reversed(route) for edit in scripts[edge]]
control=fold(edits,Counter())
assert set(control.roots)==paths and dict(control.outputs)==target and not control.inputs
print(TIP,len(scripts),counts[len(base)-1],len(paths),len(target))
print('top groups',len(plan._groups),'ancestors',len({a for p in paths for a in prefixes(p)}))
x=next(iter(target.values()))
q=max(sorted(paths),key=lambda p:p.count(b'/'))
parent=q.rsplit(b'/',1)[0]
removed=min(paths-target.keys())
for label,keys in [('empty',[]),('extra',[b'_algebra']),('sibling',[parent+b'/_algebra']),
                   ('all',[g[0][0]+b'/_algebra' for g in plan._groups if len(g)>1]),
                   ('ancestor',[parent]),('descendant',[q+b'/x']),('erased',[removed]),('present',[q])]:
    data=dict.fromkeys(keys,x)
    good=not any(comparable(p,k) for p in paths for k in keys)
    assert good==(label in ('empty','extra','sibling','all'))
    result=load(data|target if good else data)
    fixed,fast,old=load(data),load(data),load(data)
    assert plan.execute(fixed,adaptive=False)==plan.execute(fast)==old.execute(control)==good
    for i in (fixed,fast,old):
        assert result.files==i.files and result.counts==i.counts
    if label=='empty':
        direct=load(data)
        direct.serial(edits)
        assert direct.files==result.files and direct.counts==result.counts
        for i in (direct,old,fixed,fast):
            print(sum(i.work.values()),dict(i.work))
    print(label,good,*[sum(i.work.values()) for i in (old,fixed,fast)])
