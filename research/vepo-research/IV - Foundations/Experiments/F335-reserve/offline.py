from fractions import Fraction as Q
from math import comb
from functools import cache
from itertools import product
used=0
def reserve(n):
    global used
    assert used+n<=850000
    used+=n
def C(m,k):
    return comb(m,k) if k>=0 else 0

def best(h):
    # State (#observed outside K, #outside successes, unobserved K mask, active K).
    @cache
    def dp(t,y,u,x):
        if t+2-u.bit_count()==n-1:
            if y+x.bit_count()!=r or not u:return 0
            return h[x]-h[x|u]
        opts=[]
        if t<m:opts.append(dp(t+1,y,u,x)+dp(t+1,y+1,u,x))
        for j in (1,2):
            if j&u:opts.append(dp(t,y,u^j,x)+dp(t,y,u^j,x|j))
        reserve(len(opts))
        return min(opts)
    return dp(0,0,3,0)

for n in range(3,17):
    m=n-2
    peak=0
    for r in range((n-1)//2+1):
        A=C(m,r)
        B=C(m,r-1)
        assert A>=B
        D=C(m-1,r)
        t=Q(A-B,3*D) if D else 0
        assert 0<=t<=1
        u=A-D*t
        v=B
        target=Q(4*A+2*B,3)
        axes=[(-1,-1,1,1),(-1,1,-1,1)]
        prior=axes+[(1,-1,-1,-1)]
        avg=tuple(map(sum,zip(*prior)))
        assert Q(best(avg)-sum(best(h) for h in prior),3)==target
        mx=0
        for h in product((-1,1),repeat=4):
            a,b,c,d=h
            cost=Q(u*(2*a-b-c)+v*(b+c-2*d),2)
            mx=max(mx,cost-best(h))
        assert mx==target
        peak=max(peak,Q(mx,2*(A+B)))
    print(n,peak,used)
print("units",used)

