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
for n in (128,512,2048,4096):
    L=2**n
    m=n/log2(n)
    print('bits',n)
    end=inner(n//2,L)
    for t in (-2,-1,0,1):
        W=n+round(t*m)
        b=first(W,n,L)
        C=inner(b,L)
        a=outer(W-b,L,C)
        e=outer(W-n//2,L,end)
        print(t,'share',round(b/m,4),'small large limits',
              round((a/L-n/2)/m,4),round((e/L-n/2)/m,4),(t-1)/2,t)
print('including replay',2*calls)
