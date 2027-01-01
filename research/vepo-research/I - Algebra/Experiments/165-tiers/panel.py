from git_replay import TIP,snapshot
from guards import *
from tiers import optimize
files=snapshot(TIP)
paths=sorted(files)
r=6
roots=tuple(f'r{i}'.encode() for i in range(r))
for mode in ('ring','rank','paired'):
    src={p:i*r//len(paths) for i,p in enumerate(paths)}
    if mode=='ring':dst={p:(i+1)%r for p,i in src.items()}
    if mode=='rank':dst={p:i%r for i,p in enumerate(paths)}
    if mode=='paired':dst={p:i^1 for p,i in src.items()}
    before={roots[src[p]]+b'/in/'+p:files[p] for p in paths}
    out={roots[dst[p]]+b'/out/'+p:Original(roots[src[p]]+b'/in/'+p) for p in paths}
    plan=Plan(roots,tuple(sorted((p,Guard.PRESENT) for p in before)),tuple(sorted(out.items())))
    for d in (7,10,13,16,19):
        z=optimize(plan,d)
        t=before
        for row in z.schedule.layers:
            for atom in reversed(row):t=apply(atom,t)
        assert t==apply(plan,before) and z.schedule.depth<=d
        print(mode,d,z.cost-r,z.schedule.work,z.schedule.depth,z.levels,flush=True)
