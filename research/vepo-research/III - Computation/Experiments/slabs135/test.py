from functools import cache
from collections import Counter
import sys
print(sys.version)
ct=Counter()
@cache
def E(p,d,k):
    if not d or p<=k:return 0
    if k==1:return B(p,d)
    return min(max(q-1+E(p-1,d-1,k),E(p-q,d,k-1)) for q in range(1,p+1))
def B(p,d):
    s=min(p,d)
    return s*p-s*(s+1)//2
def G(n,p,d):
    return n*B(p,d)+(n-1)*min(p,d)
@cache
def F(n,p,d):
    if not d or not p:return (0,0,0)
    opts=[]
    for q in range(1,p+1):
        t=p-q
        for r in (1,n):
            fail=r*q-1+F(n,p-1,d-1)[0] if p>1 and d>1 else r*q-1
            success=G(n,t,d)
            if r==1:success+=n*q*min(d,t)+q*(d<t)
            opts.append((max(fail,success),q,r))
            ct['splits']+=1
    return min(opts)
from itertools import combinations
def exact(n):
    full=(1<<n)-1
    @cache
    def V(u,known,d,k):
        ct['states']+=1
        assert ct['states']<500000
        if not u and not known:return 0
        if not k:return 10**8
        best=10**8
        for q in range(u+1):
            for w in range(len(known)+1):
                if not q+w:continue
                for idx in combinations(range(len(known)),w):
                    for rows in range(1,full+1):
                        ct['actions']+=1
                        assert ct['actions']<=3500000
                        width=(w+q)*rows.bit_count()
                        if not q and not any(known[i]&rows for i in idx):continue
                        now=[z&~rows if i in idx else z for i,z in enumerate(known)]+[full^rows]*q
                        got=sum(z.bit_count() for z in known)+q*n-sum(z.bit_count() for z in now)
                        success=width-got+V(u-q,tuple(sorted(z for z in now if z)),min(d,u-q),k-1)
                        worst=success
                        if d:
                            for j in range(q):
                                if worst>=best:break
                                left=u-j-1
                                worst=max(worst,width-1+V(left,known+(full,)*j,min(d-1,left),k))
                        best=min(best,worst)
        return best
    return V
for n,P in [(2,5),(3,4),(4,3)]:
    V=exact(n)
    for p in range(1,P+1):
        for d in range(p+1):
            for k in range(1,p+2):
                ans=V(p,(),d,k)
                ct['games']+=1
                if k==1:assert ans==G(n,p,d),(n,p,d,k,ans)
                if k==2:assert ans==F(n,p,d)[0],(n,p,d,k,ans,F(n,p,d))
                if k>1:
                    assert ans<=E(p,d,k-1)
                    if B(p,d)<=n*p-1:assert ans==E(p,d,k-1),(n,p,d,k,ans,E(p,d,k-1))
    print(n,ct,flush=True)

