from itertools import product
from random import Random

def span(rows):
    s={0}
    for x in rows:s|={y|x for y in s}
    return s

def solve(required,allowed,n):
    def box(lo,hi):
        return {x for x in range(1<<n) if x&lo==lo and x&hi==x}
    opts=[box(a,b) for a,b in zip(required,allowed)]
    join=min(len(span(rows)) for rows in product(*opts))
    parts={(0,0)}
    for a,b in zip(required,allowed):
        parts|={(x|a,y|b) for x,y in parts}
    boxes=[box(x,y) for x,y in parts]
    def hit(boxes,k):
        if not boxes:return ()
        if k<=0:return None
        for p in sorted(min(boxes,key=len)):
            z=hit([b for b in boxes if p not in b],k-1)
            if z is not None:return (p,)+z
    return join,hit(boxes,join-1)

rng=Random(176)
for n in (3,4,5):
    for i in range(2000):
        lo=tuple(rng.randrange(1,1<<n) for _ in range(n))
        hi=tuple(x|rng.randrange(1<<n) for x in lo)
        if sum((x^y).bit_count() for x,y in zip(lo,hi))>8:continue
        j,s=solve(lo,hi,n)
        if s:
            print(n,i,lo,hi,j,s)
            break
    else:
        print(n,'no gap')
        continue
    break
