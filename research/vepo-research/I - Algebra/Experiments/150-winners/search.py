from parity import parts,vector
from evidence import partition,join
from functools import cache
k=4
p=[partition(k,((i,m.index(x)) for i,x in enumerate(m))) for m in parts(k,k)]
flags=[(a,b) for a in p for b in p if join(a,b)==a]
masks=[sum(((vector(f)&vector(g,True)).bit_count()%2)<<i for i,g in enumerate(flags)) for f in flags]
def rank(state):
    basis={}
    for m in masks:
        x=m&state
        while x:
            b=x.bit_length()
            if b not in basis:
                basis[b]=x
                break
            x^=basis[b]
    return len(basis)
@cache
def tight(state,n):
    if not state:return () if not n else None
    if tight.cache_info().misses>250000:raise RuntimeError('bound')
    if rank(state)!=n:return None
    candidates=sorted({m&state for m in masks if m&state},key=lambda m:(m.bit_count(),m))
    seen=[]
    for x in candidates:
        if any(not y&~x for y in seen):continue
        seen.append(x)
        z=tight(state^x,n-1)
        if z is not None:
            i=next(i for i,m in enumerate(masks) if m&state==x)
            return ((i,(x&-x).bit_length()-1),)+z
s=(1<<len(flags))-1
out=tight(s,rank(s))
print(len(flags),rank(s),out,tight.cache_info())
if out is not None:
    assert len(out)==rank(s)
    for t,(i,j) in enumerate(out):
        assert masks[i]>>j&1 and not any(masks[a]>>j&1 for a,b in out[:t])
