from test_modes import *
from modes import packing
from functools import lru_cache
from collections import Counter
from progress import _bits
cube=list(product((0,1),repeat=3))
boxes=[]
for p in product((0,1,None),repeat=3):
    boxes.append(sum(1<<i for i,x in enumerate(cube) if all(y is None or y==z for y,z in zip(p,x))))
counts=Counter()
steps=0
for fmask in range(1,256):
    allowed=[s for s in boxes if not s&~fmask]
    @lru_cache(None)
    def cover(rem):
        global steps
        steps+=1
        assert steps<=2000000
        if not rem:return 0
        return 1+min(cover(rem&~s) for s in allowed if s&rem)
    truth=cover(fmask)
    paths=[diamonds(cube[i]) for i in _bits(fmask)]
    f=prepare(factor(*build(paths)))
    bundles=[set(arcs(p)) for p in paths]
    ans,possible,psteps=partition(f,bundles)
    low,csteps=packing(f,bundles)
    steps+=psteps+csteps
    assert len(low)<=truth==len(ans)
    for z,ok in enumerate(possible):
        pts=sum(1<<i for j,i in enumerate(_bits(fmask)) if z>>j&1)
        assert ok==any(not pts&~s for s in allowed)
    counts[truth,len(low)]+=1
print(sorted(counts.items()),steps)
