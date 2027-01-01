from math import comb,log2
calls=0
def choose(n,k):
    global calls
    assert calls<250000
    calls+=1
    return comb(n,k)
def inner(b,L):
    # May truncate high degrees if already sufficient to bound C below the desired threshold.
    lo,hi=0,4*b*L.bit_length()
    if choose(b+hi,b+1)<=L:return None
    while hi-lo>1:
        t=(lo+hi)//2
        if choose(b+t,b+1)<=L:lo=t
        else:hi=t
    return choose(b+lo,b)+b*(L-choose(b+lo,b+1))//(lo+1)
def outer(a,L,C):
    if C>=L:return C+a*L
    if (a+2)*C>=L:return C*(a+1)+a*(L-C)//2
    return None
def first(w,n,L):
    lo,hi=1,n//3
    while hi-lo>1:
        b=(lo+hi)//2
        C=inner(b,L)
        if C!=None and outer(w-b,L,C)!=None:hi=b
        else:lo=b
    return hi
from math import log
from functools import lru_cache
inner=lru_cache(None)(inner)
for n in (256,1024,4096,8192):
    L=2**n
    u=log2(n)
    scale=n/(u*u)
    base=n/2-n/u
    for k in (-.5,0,.5):
        W=round(n-n/u+k*scale)
        b=first(W,n,L)
        C=inner(b,L)
        assert C and (W-b+2)*C>=L
        prev=inner(b-1,L)
        assert prev==None or (W-b+3)*prev<L
        small=outer(W-b,L,C)
        widths={round(n/2-j/8*log(2)*n/u) for j in (0,4,6,7,8,9,10,12,14)}
        large,j=max((outer(W-i,L,inner(i,L)),i) for i in widths)
        print(n,k,b,j,'corrections',round((small/L-base)/scale,4),
              round((large/L-base)/scale,4),'limit',round((k+1/log(2))/2,4),round(k+log(2),4))
print('including replay',2*calls)
