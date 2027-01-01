from git_replay import TIP,snapshot
from guards import move,apply
from vacancies import relocate
tree=snapshot(TIP)
roots=sorted(tree)
for shift in (0,1,5,17,25):
    mapping=dict(zip(roots,roots[shift:]+roots[:shift]))
    for mode in (0,1,2):
        if mode==2 and shift:continue
        r=roots+[b'unused-leaf'] if mode==1 else roots
        z=relocate(r,mapping,low_peak=mode==2)
        state=tree
        for p,q in z.steps:state=apply(move(p,q),state)
        assert state==apply(z.plan,tree)=={q:tree[p] for p,q in mapping.items()}
        if mode==1:assert apply(z.plan,tree|{r[-1]:tree[roots[0]]}) is None
        print(shift,mode,len(roots),z.cycles,z.holes,len(z.steps),z.scratch,z.peak,flush=True)
