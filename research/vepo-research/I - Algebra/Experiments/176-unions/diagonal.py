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

lo,hi=(2,1,4,8),(14,9,15,10)
print(solve(lo,hi,4))
for h in product(*[[x for x in range(16) if a&x==a and x&b==x] for a,b in zip(lo,hi)]):
    j,s=solve(lo,h,4)
    if s:print(h,j,s)
