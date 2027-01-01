from cost201 import *
from itertools import accumulate
from fractions import Fraction
@cache
def sums(n):return [0]+list(accumulate(binom(n)))
def interval(n,l,r):
    if r<l or r<0 or l>n:return 0
    return sums(n)[min(n,r)+1]-sums(n)[max(0,l)]
last=0
for n in range(2,801):
    vals=[mean(n,2,0)]
    for s in range(n):
        t=n-1-s
        diff=0
        W.charge('change',1,6000000)
        if s%2:
            i=(s-1)//2
            diff-=binom(s)[i]*interval(t,1-i,n//2-1-i)
        if t%2:
            j=(t+1)//2
            diff+=binom(t)[j]*interval(s,(n+1)//2-j,n-2-j)
        vals.append(vals[-1]+diff)
    if n<=32 or n in (48,64,96,128):
        assert all(v==mean(n,2,i) for i,v in enumerate(vals)),n
    top=mean(n,2,n+1)
    assert mean(n,2,n+2)==top
    opt=min(min(vals),top,mean(n,2,-1))
    cnt=2**n+4
    tier=int(top-opt>cnt)+int(top-opt>=2*cnt)
    if last!=tier or n in (128,256,512,800):
        print(n,tier,(top-opt)/cnt,vals.index(min(vals)),flush=True)
    last=tier
print(W)
