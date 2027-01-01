from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
from progress import Progress
from makespan import optimize
from random import Random
rng=Random(174)
base=Progress(jobs)
last={};arcs=set()
for i,job in enumerate(jobs):
    for p in job.roots:
        if p in last:arcs.add((last[p],i))
        last[p]=i
n=len(jobs)
h=[1]*n
for i,j in sorted(arcs):h[j]=max(h[j],h[i]+1)
marked=sorted(set(base.first.values()))
def sizes(p):
    a=p.index.down
    return sum(x.bit_count()-1 for x in a),sum((a[i]&p.index.keep).bit_count()-1 for i in range(n) if p.index.keep>>i&1)
print(TIP,n,len(marked),len(arcs),max(h),base.index.size,sizes(base),flush=True)
for slack in (0,1,4,12):
    deadline=max(h)+slack
    try:z=optimize(n,arcs,marked,deadline)
    except OverflowError:
        print('capped',slack,flush=True)
        continue
    assert all(z.levels[i]<z.levels[j] for i,j in arcs)
    order=sorted(range(n),key=lambda i:z.levels[i])
    pos={i:j for j,i in enumerate(order)}
    batch=[jobs[i] for i in order]
    plan=Progress(batch,[(pos[i],pos[j]) for i,j in z.barriers])
    assert plan.target==base.target and plan.index.size==z.tags
    print(slack,z.tags,(z.tags-1).bit_length(),z.lower,z.visited,len(z.barriers),sizes(plan),flush=True)
    print(*z.levels,flush=True)
    for tag in range(plan.index.size) if plan.index.size<200 else rng.sample(range(plan.index.size),50):
        I=plan.index.lift(tag)
        a=compile_edits(p for i,p in enumerate(batch) if I>>i&1)
        assert compose(a,plan.repair(tag))==plan.target
