"""Exact small game with separate erasures and a common threshold."""
from functools import cache
from itertools import product


@cache
def possible(a,b,c,d,e,f,k):
    if a>d or c>b or (a==b and c==d):
        return True
    if not k:
        return False
    for j in range(min(a,c),max(b,d)):
        def outcomes(lo,hi,m):
            if m:
                yield lo,hi,m-1
            if lo<=j:
                yield lo,min(j,hi),m
            if j<hi:
                yield max(lo,j+1),hi,m
        if all(possible(x,y,u,v,h,i,k-1)
               for (x,y,h),(u,v,i) in product(outcomes(a,b,e),outcomes(c,d,f))):
            return True
    return False


def run(where,build=False):
    n=0
    for size in range(1,10):
        for e,f in product(range(3),repeat=2):
            k=(size-1).bit_length()+e+f
            if size==1:
                k=0
            if size==2:
                k=1+max(e,f)
            assert possible(1,size,1,size,e,f,k)
            assert k==0 or not possible(1,size,1,size,e,f,k-1)
            n+=1
    print(n,"exact small games including the two-price exception",possible.cache_info())
