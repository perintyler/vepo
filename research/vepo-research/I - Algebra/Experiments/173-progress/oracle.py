from itertools import combinations,product
from collections import Counter
from progress import Progress,Ideals
from library import box
from guards import *
c=Counter()
K=Leaf(7,b'a')
for n in range(1,6):
    pairs=list(combinations(range(n),2))
    for g in range(1<<len(pairs)):
        edges=[e for i,e in enumerate(pairs) if g>>i&1]
        jobs=[put(bytes([97+i]),K,Guard.ABSENT) for i in range(n)]
        # Repeat some paths, always applying chronological toggles.
        for step in range(2):
            if step:
                jobs=[put(b'x',K,Guard.ABSENT) if i==0 else delete(b'x',K) if i==n-1 else j for i,j in enumerate(jobs)]
            p=Progress(jobs,edges)
            all_edges=edges+([(0,n-1)] if step and n>=2 else [])
            valid=[s for s in range(1<<n) if all(not s>>j&1 or s>>i&1 for i,j in all_edges)]
            full=Ideals(p.index.down,(1<<n)-1)
            assert set(full.unrank(i) for i in range(full.size))==set(valid)
            tags={}
            for s in valid:
                partial=compile_edits(job for i,job in enumerate(jobs) if s>>i&1)
                tag=p.tag(s)
                assert compose(partial,p.repair(tag))==p.target
                if p.index.lift(tag)==s:
                    tags[tag]=box(partial,p.target)
                c['ideals']+=1
            assert len(tags)==p.index.size
            assert all(a.conflicts(b) for a,b in combinations(tags.values(),2))
            c['orders']+=1
            assert c['ideals']<=80000
print(c)
