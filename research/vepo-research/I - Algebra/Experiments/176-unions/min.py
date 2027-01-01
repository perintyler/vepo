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

lo,hi=(10,1,14,8),(14,9,15,10)
def show(lo,hi):
    j,s=solve(lo,hi,4)
    if s:print(lo,hi,j,s)
for k in range(4):
    show(lo[:k]+lo[k+1:],hi[:k]+hi[k+1:])
    show(tuple(x&~(1<<k) for x in lo),tuple(x&~(1<<k) for x in hi))
for i in range(4):
    for k in range(4):
        if hi[i]>>k&1:
            show(tuple(x&~(1<<k) if t==i else x for t,x in enumerate(lo)),hi)
            if not lo[i]>>k&1:show(lo,tuple(x&~(1<<k) if t==i else x for t,x in enumerate(hi)))
