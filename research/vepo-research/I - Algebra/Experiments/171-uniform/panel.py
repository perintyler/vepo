from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
from uniform import solve
from supports import solve as least
for n in (8,32,249):
    c=Counter()
    for b in range(0,len(jobs),n):
        row=jobs[b:b+n]
        start=Plan()
        cases=[start]
        for a in row:
            start=compose(start,a)
            cases.append(start)
        t=cases[-1]
        # New first touches must change their value in this panel.
        # Check every such adjacent pair for infeasibility. Check whole
        # constant-root runs for feasibility. This certifies the optimum.
        groups=[]
        for p in cases:
            if not groups or groups[-1][-1].roots!=p.roots:
                if groups:
                    prev=groups[-1][-1]
                    assert solve([(prev,t),(p,t)]) is None
                groups.append([])
            groups[-1].append(p)
            f=least(p,t).repair
            c['single']+=1;c['roots']+=len(f.roots);c['writes']+=len(f.updates())
        for grp in groups:
            x=solve((p,t) for p in grp)
            assert x
            c['group']+=1;c['shared']+=len(x.roots);c['updates']+=len(x.updates())
            c['max']=max(c['max'],len(grp))
    print(TIP,n,c,flush=True)
