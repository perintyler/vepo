from batches import Schedule,Batches
from source import TIP,paths,target
from git_replay import Index
from guards import prefixes
above=sorted({p for q in paths for p in prefixes(q)})
roots=tuple(p for p in above if b'/' not in p)
dense=[p+s for p in above for s in (b'/_q1',b'/_q2')]
print(TIP,len(paths),len(roots))
for plan in (Schedule((),()),Schedule((),roots),Schedule(roots,()),Schedule(tuple(above),())):
    t=Batches(paths,plan)
    print(len(plan.first),len(plan.second),t.profile)
    for keys in ([],dense,[dense[0]],[min(paths-target.keys())],[above[0]],[min(paths)+b'/x']):
        for external in (False,True):
            idx=Index()
            for k in keys:idx.change(k,next(iter(target.values())))
            idx.work.clear()
            ok,b=t.validate(idx,external)
            assert ok==(not keys or keys[0] in dense)
            assert sum(b)==sum(idx.work.values())<=t.profile[0 if external or any(idx.counts[p] for p in plan.first) else 1]
            if not keys or len(keys)>1:print(len(keys),external,b)
