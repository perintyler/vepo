from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
from supports import solve,contained
for n in (8,32,249):
    c=Counter()
    for b in range(0,len(jobs),n):
        batch=jobs[b:b+n]
        t=compile_edits(batch)
        left=[Plan()];right=[Plan()]
        for a in batch:left.append(compose(left[-1],a))
        for a in reversed(batch):right.append(compose(a,right[-1]))
        for i in range(1,len(batch)):
            p,s=left[i],right[len(batch)-i]
            y=finish(p,t);z=solve(p,t)
            assert z.least and contained(z.repair.roots,s.roots)
            c['boundaries']+=1
            c['known']+=len(p.roots)
            c['whole']+=len(y.roots)
            c['suffix']+=len(s.roots)
            c['least']+=len(z.repair.roots)
            c['net']+=len(z.repair.updates())
            c['better']+=int(s.roots!=z.repair.roots)
            c['raw']+=sum(map(len,ops[b+i:b+n]))
    print(TIP,n,c,flush=True)
