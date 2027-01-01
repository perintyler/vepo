from functools import cache
from itertools import combinations_with_replacement as comb
leaf=(1,())
def wrap(flag,kids):
    return ((flag,tuple(sorted(kids))),) if flag or kids else ()
@cache
def size(f):
    return sum(1+size(c) for _,c in f)
@cache
def probes(f):
    # zero, negative leaf result (or None), outside on positive, flag, inside, boolean outside
    out=set()
    for i,(a,ch) in enumerate(f):
        rest=f[:i]+f[i+1:]
        out.add((rest,tuple(sorted(rest+wrap(0,ch))) if a else None,rest,a,ch,rest))
        for z,l,p,b,s,h in probes(ch):
            out.add((tuple(sorted(rest+wrap(a,z))),None if l is None else tuple(sorted(rest+wrap(a,l))),
                     tuple(sorted(rest+wrap(0,p))),b,s,tuple(sorted(rest+h))))
    return tuple(out)
def val(f,cap=None):
    if not f or cap==0:return 0
    if cap is not None and cap>=2*size(f):cap=None
    if cap is None and len(f)>1:
        return sum(val((t,)) for t in f)
    return dp(f,cap)
@cache
def dp(f,k):
    assert dp.cache_info().currsize<1000000
    best=size(f)
    for z,l,p,a,ch,h in probes(f):
        if l is not None:best=min(best,1+val(l,k))
        if not ch:continue
        cost=1+val(z,k)
        if cost>=best:continue
        for m in range(1,(2+2*size(ch) if k is None else min(k+1,2+2*size(ch)))):
            cost=max(cost,1+val(p,None if k is None else k-m)+val(tuple(sorted(ch+((leaf,) if a and m==1 else ()))),m))
            if cost>=best:break
        best=min(best,cost)
    return best
def boolean(f):
    return sum(binary(t) for t in f)
@cache
def binary(t):
    best=size((t,))
    for z,l,p,a,ch,h in probes((t,)):
        if l is not None:best=min(best,1+boolean(l))
        if ch and (a,ch)!=t:
            best=min(best,1+max(boolean(z),boolean(h)+binary((a,ch))))
    return best
@cache
def trees(n):
    return tuple((1,c) for c in forests(n-1))
def forests(n,least=1):
    if n==0:yield ()
    for k in range(least,n+1):
        for t in trees(k):
            for f in forests(n-k,k):
                if not f or k<size((f[0],)) or t<=f[0]:
                    yield (t,)+f
if __name__=='__main__':
    for n in range(1,10):
        for t in trees(n):
            b=binary(t)
            x=val((t,))
            assert x<=b,(t,b,x)
            if b!=x:
                print('GAP',n,b,x,t)
                quit()
        print(n,len(trees(n)),dp.cache_info(),binary.cache_info(),flush=True)
