from git_replay import TIP,git,changes,fold,snapshot,Index
from guards import prefixes
from collections import Counter,defaultdict
from itertools import pairwise
from random import Random
from lattice import checkpoint
ids=git('rev-list','--first-parent','--reverse',TIP).decode().splitlines()
jobs=[changes(a,b) for a,b in zip([None]+ids,ids)]
paths=defaultdict(list)
for i,job in enumerate(jobs):
    for path,old,new in job:
        seq=paths[path]
        assert (seq[-1][1] if seq else None)==old
        seq.append((i,new))
assert all(not any(p in paths for p in prefixes(path)) for path in paths)
h=4
n=len(jobs)
pairs=Counter()
precede=set()
for seq in paths.values():
    for (i,leaf),(j,_) in pairwise(seq):
        precede.add((i,j))
        if leaf is not None:pairs[i,j]+=1
rules=[(i,a,j,a) for i,j in sorted(precede) for a in range(1,h)]
target=[i*h//n for i in range(n)]
final=snapshot(TIP)
ref=fold([e for job in jobs for e in job],Counter())
assert ref is not None
def residence(x):return sum(w*(x[j]-x[i]) for (i,j),w in pairs.items())
def late(x):return sum(abs(a-b) for a,b in zip(x,target))
print(TIP,n,len(paths),sum(map(len,jobs)),len(precede),sum(pairs.values()),len(final),residence(target))
for name,a,b in [('zero',0,0),('residence',1,0),('milestone',0,1),('mixed',1,1)]:
    slope=Counter()
    for (i,j),w in pairs.items():
        slope[i]-=w
        slope[j]+=w
    cost=[[a*slope[i]*t+b*abs(target[i]-t) for t in range(h)] for i in range(n)]
    z=checkpoint(cost,rules)
    assert z and z.maximum(z.least) and z.maximum(z.greatest)
    rng=Random(124)
    checked=Counter()
    for menus in [z.least,z.greatest]:
        for take in [lambda row:row[0],lambda row:row[-1],rng.choice]:
            assignment=[take(row) for row in menus]
            assert z.optimal(assignment)
            assert z.cost==a*residence(assignment)+b*late(assignment)
            order=sorted(range(n),key=assignment.__getitem__)
            index=Index()
            for i in order:index.serial(jobs[i])
            assert index.files==final
            plan=fold([e for i in order for e in jobs[i]],Counter())
            assert plan==ref
            checked.update(schedules=1,reordered=order!=list(range(n)),writes=index.work['write'])
    print(name,z.cost,z.volume,Counter(map(len,z.least)),Counter(map(len,z.domains)),len(z.optimal_rules),len(z.menu_rules),checked)
