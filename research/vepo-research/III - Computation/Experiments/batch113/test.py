from functools import cache
@cache
def f(n,d,k):
    if not n:return 0
    if not k:return 10**9
    if not d or n<=k:return 0
    return min(max(q-1+f(n-1,d-1,k),f(n-q,d,k-1)) for q in range(1,n+1))

import math
from itertools import combinations
@cache
def choose(n,d,k):
    assert k>0
    if k==1 or not d:return n
    return min(range(1,n+1),key=lambda q:max(q-1+f(n-1,d-1,k),f(n-q,d,k-1)))
def play(n,d,k,mask):
    active=list(range(n))
    sent=tried=hits=miss=0
    while active:
        q=choose(len(active),d-miss,k-hits)
        group=active[:q]
        sent+=q
        for i,x in enumerate(group):
            tried+=1
            if mask>>x&1:
                active.pop(i)
                miss+=1
                break
        else:
            active=active[q:]
            hits+=1
    assert hits<=k and miss==mask.bit_count() and tried<=sent
    return sent-n,tried-n
runs=0
for n in range(1,11):
    for k in range(1,n+1):
        for d in range(n+1):
            hi=0
            for mask in range(1<<n):
                if mask.bit_count()<=d:
                    runs+=1
                    sent,tried=play(n,d,k,mask)
                    hi=max(hi,sent)
            assert hi==f(n,d,k)
            lo,up=max(n,n*d/(4*k)),n+d*(math.ceil(n/k)-1)
            assert lo<=n+hi<=up
    print('exhaustive',n,runs,flush=True)
assert runs<=1000000
# restricted no-failure-bound recurrence
@cache
def free(n,k):
    if k==1:return n*(n-1)//2
    if k>=n:return 0
    return min(max(q-1+free(n-1,k),free(n-q,k-1)) for q in range(1,n+1))
a=0.0
for k in range(1,33):
    a=(a+math.sqrt(a*a+4))/2
    c=1/(2*a*a)
    for n in range(1,257):
        v=free(n,k)
        assert c*max(0,n-k)**2-1e-7<=v<=c*(n+k)**2+1e-7
        if n<=10:assert v==f(n,n,k)
    if k in (1,2,3,4,8,16,32):print('constant',k,c,'at 256',v,v/256**2)
print('dp',f.cache_info(),free.cache_info())
print('transitions upper',sum(range(1,257))*32+11**4+11**4)

