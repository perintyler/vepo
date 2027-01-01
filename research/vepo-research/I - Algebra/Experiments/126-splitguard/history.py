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
