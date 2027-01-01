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
from curvature import convex
from guards import Plan,compose
n=len(jobs)
pairs=Counter((i,j) for seq in paths.values() for (i,_),(j,_) in pairwise(seq))
final=snapshot(TIP)
ref=fold([e for job in jobs for e in job],Counter())
assert ref is not None
print(TIP,n,len(paths),sum(map(len,jobs)),len(pairs),sum(pairs.values()),len(final))
for h in [3,4]:
    target=[i*h//n for i in range(n)]
    unary=[[abs(t-target[i]) for t in range(h)] for i in range(n)]
    def evaluate(name,x,z=None,power=None,scale=1):
        assert all(x[i]<=x[j] for i,j in pairs)
        freq=Counter()
        for (i,j),w in pairs.items():freq[x[j]-x[i]]+=w
        split=sum(w for k,w in freq.items() if k)
        late=sum(unary[i][p] for i,p in enumerate(x))
        if z:
            assert z.optimal(x)
            assert z.cost==scale*late+sum(k**power*w for k,w in freq.items())
        index=Index()
        total=Plan()
        work=Counter()
        roots=0
        for p in range(h):
            edits=[e for i,job in enumerate(jobs) if x[i]==p for e in job]
            plan=fold(edits,work)
            roots+=len(plan.roots)
            assert index.execute(plan)
            total=compose(total,plan)
        assert total==ref and index.files==final
        assert roots==len(paths)+split
        print(h,name,z.cost if z else None,z.volume if z else None,late,
              tuple(freq[k] for k in range(h)),split+late,roots,index.work['write'],
              index.work['shape'],index.work['value'],work['compose'],work['parts'])
    evaluate('base',target)
    for name,power,scale in [('linear',1,1),('quadratic',2,1),('chord',1,h-1)]:
        z=convex([[v*scale for v in row] for row in unary],
                 [(i,j,[w*d**power for d in range(h)]) for (i,j),w in pairs.items()])
        for label,menus,take in [('lo',z.least,0),('hi',z.greatest,-1)]:
            evaluate(name+label,[m[take] for m in menus],z,power,scale)
