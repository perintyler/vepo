from fractions import Fraction as F
from functools import cache
from collections import Counter
from math import log1p
if not __debug__:raise RuntimeError
events=Counter(prior=8000,reserve=7000)
def tick(key,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[key]+=n

@cache
def scores(m):
    result={(0,)*m}
    for a in range(1,m//2+1):
        b=m-a
        for x in scores(a):
            for y in scores(b):
                tick("split")
                result.add(tuple(sorted([u+b*b for u in x]+[v+a*a for v in y])))
    return result

def A(j,n):return (j**3-j)//3+j*(n-j)
def exact(n,d):
    u=min(F(n-1),d*n)
    j=int(u)
    return ((n**3-n)//3+u*(n-1)**2-A(j,n)-(u-j)*(A(j+1,n)-A(j,n)))/n**3
def adversary(scores,d):
    n=len(scores)
    left=d*n
    total=F(sum(scores))
    for x in scores[:-1]:
        total+=(scores[-1]-x)*min(left,1)
        left=max(0,left-1)
    return total/n**3

for m in range(1,10):
    answers=scores(m)
    for d10 in (0,1,3,5,8,9):
        d=F(d10,10)
        tick("shape",len(answers))
        expct=exact(m,d)
        assert max(adversary(s,d) for s in answers)==expct
        q=F(1,3)+d-d**3/3
        assert expct*m*m<=q*m*m-d*(2*m-1)
    comb=tuple(sorted((m-i)**2+i-1 for i in range(1,m+1)))
    for j in range(m+1):assert sum(comb[:j])==A(j,m)
    print("size",m,len(answers),events.total(),flush=True)

def terminal(q,N):
    # epsilon=1/q. Retain uniform mass on first n/q ranks,
    # place removed mass on rank one. W[n] to touch last word.
    W=[0.]
    prefix=[0.,0.]
    tick("recurrence",N)
    for n in range(1,N+1):
        j,r=divmod(n,q)
        partial=W[n-j-1]*(r/q) if r else 0
        add=(prefix[n]-prefix[n-j]+partial)/n
        W.append(1+(1-1/q)*W[n-1]+add)
        prefix.append(prefix[-1]+W[n])
        assert W[n]<=n+1e-6
        if n in (100,1000,10000,N):
            scale=2*q*q*log1p(n/(2*q*q))
            print("law",n,q,round(W[n],5),round(scale,5),round(W[n]/scale,6))
for q in (5,20,100,1000):terminal(q,26000)
print(events,events.total())

