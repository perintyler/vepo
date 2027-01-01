from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb
from quota import strategy, balanced_omission, resolve, _rank
used=0
def charge(q=1):
    global used
    assert used+q<=860000
    used+=q
def test(n,k,r):
    N=1<<n
    K=1<<k
    special=K-1
    bits=[1<<i for i in range(n)]
    plan=strategy(n,special,r+1)
    def unresolved(x,b):
        return int(resolve(n,r+1,b,x&~b) is None)
    branch=[]
    alternate=[]
    for x in range(N):
        charge(k)
        value=Q(0)
        for b in bits[:k]:
            count=(x&(special^b)).bit_count()
            p=plan.switch_probability if count==plan.switch_after else Q(0)
            value+=(1-p)*unresolved(x,b)+p*unresolved(x,K)
        branch.append(value/k)
        if plan.ordinary_first:
            alternate.append(unresolved(x,balanced_omission(n,special,r+1,x&~special)))
    worst=0
    for h in product((-1,1),repeat=K):
        charge(N)
        w=[1+(-1)**(x>>k).bit_count()*h[x%K] for x in range(N)]
        @cache
        def dp(u,z):
            if u.bit_count()==1:
                return (w[z]+w[z|u])*int(z.bit_count()==r)
            charge(u.bit_count())
            return min(dp(u^j,z)+dp(u^j,z|j) for j in bits if j&u)
        cost=sum(a*b for a,b in zip(w,branch))
        if alternate:assert cost==sum(a*b for a,b in zip(w,alternate))
        worst=max(worst,Q(cost-dp(N-1,0),N))
    assert worst==plan.regret
    return plan.ordinary_first
cases=certs=0
for n in range(2,6):
    for k in range(1,min(4,n)):
        for r in range(n):
            certs+=test(n,k,r)
            cases+=1
print("oracle",cases,certs,used)
for mask in range(1,512):
    ranks=[0]*10
    for x in range(mask+1):
        if x&~mask:continue
        charge()
        q=x.bit_count()
        assert _rank(mask,x)==ranks[q]
        ranks[q]+=1
print("ranks",used)
def C(m,t):
    return comb(m,t) if 0<=t<=m else 0
trials=0
for n in range(2,27):
    for k in range(1,n):
        for r in range(n):
            charge(k)
            a=[C(n-k,r-j) for j in range(k)]
            c=[C(k-1,j)*v for j,v in enumerate(a)]
            d=max([0]+[v-(k-j)*(c[j-1] if j else 0)-(j+1)*(c[j+1] if j+1<k else 0) for j,v in enumerate(c)])
            p=strategy(n,(1<<k)-1,r+1)
            assert p.regret==Q(sum(c)*(k-1),k*2**(n-1))+Q(d,k*(k+1)*2**(n-1))
            assert p.ordinary_first==(d==0 and all((x+y)%k==0 for x,y in zip(a,a[1:])))
            trials+=1
print("formula",trials)
print("units",used)

