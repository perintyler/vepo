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
from chains import frontier
from pathlib import Path
times=list(map(int,(Path(__file__).parents[1]/'174-makespan'/'panel.txt').read_text().splitlines()[2].split()))
assert len(times)==n and all(times[i]<times[j] for i,j in arcs)
order=sorted(range(n),key=times.__getitem__)
pos={i:j for j,i in enumerate(order)}
F=sorted(marked,key=pos.__getitem__)
def pairs(down):
    return [(i,j) for j,v in enumerate(down) for i in range(j) if v>>i&1]
E=[(i,j) for j,y in enumerate(F) for i,x in enumerate(F) if x!=y and base.index.down[y]>>x&1]
z=frontier([times[i] for i in F],E,beam=128)
print(z.best,z.ties,z.transitions,z.peak,z.exact)
for q in sorted({z.best,z.ties,min(z.best,35),min(z.best,163)}):
    down=z.at(q)
    batch=[jobs[i] for i in order]
    p=Progress(batch,[(pos[F[i]],pos[F[j]]) for i,j in pairs(down)])
    assert p.target==base.target and p.index.size==93+q
    assert sizes(p)[1]==4186-q
    print(q,p.index.size,(p.index.size-1).bit_length(),sizes(p),flush=True)
    for tag in rng.sample(range(p.index.size),10):
        ideal=p.index.lift(tag)
        a=compile_edits(x for i,x in enumerate(batch) if ideal>>i&1)
        assert compose(a,p.repair(tag))==p.target
