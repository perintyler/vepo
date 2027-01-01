from functools import cache
from fractions import Fraction as Q
from itertools import product
from math import comb,prod
used=0
def reserve(q=1):
    global used
    assert used+q<=895000
    used+=q
def scalar(w):
    assert sum(w)==len(w)*N and min(w)>=0
    @cache
    def best(z,u):
        if u.bit_count()==1:
            return w[z]+w[z|u] if z.bit_count()==r else 0
        reserve(u.bit_count())
        return min(best(z,u^i)+best(z|i,u^i) for i in bits if u&i)
    return Q(best(0,N-1),N*N)
def wt(a):
    w=[N*(1+sum(v*c for v,c in zip(a,row))) for row in chars]
    assert all(x.denominator==1 for x in w)
    return [int(x) for x in w]
def axes(k):
    for j in range(k):
        for s in (-1,1):
            yield tuple(s*(j==i) for i in range(n))
    if k==n:
        for sig in product((-1,1),repeat=n):
            if n%2 and prod(sig)<0:continue
            yield tuple(Q(s,n-1-n%2) for s in sig)
for n in range(2,8):
    bits=[1<<i for i in range(n)]
    N=1<<n
    chars=[tuple((-1)**((x&~i).bit_count()) for i in bits) for x in range(N)]
    count=0
    for r in range(n):
        p=Q(comb(n-1,r),N//2)
        s=(-1)**r
        for k in range(1,n+1):
            exception=k==n and (n==2 or n==3 and r==1)
            target=Q(2*(k-1),k) if exception else max(Q(1,2),Q(k-1,k))
            def damage(a):
                reserve()
                slopes=[s*v for v in a]
                avg=Q(sum(slopes),max(2,k))
                return avg-min(slopes)
            assert max(map(damage,axes(k)))==target
            if n==2 and k==n:
                # Full parity coefficient added to concentrate probability on one row.
                w=[0]*4
                w[1 if r==0 else 2]=16
                adverse=scalar(w)
                pooled=scalar([0,8,8,0])
            else:
                a=[-s]+[s*int(exception)]*(n-1)
                adverse=scalar(wt(a))
                if k==1:
                    adverse=(adverse+scalar(wt([-v for v in a])))/2
                    pooled=p
                else:
                    # Integer scale k*N for the averaged law, cancelling after optimization.
                    rows=[sum(a[:k]) if i<k else 0 for i in range(n)]
                    mass=[k+sum(v*c for v,c in zip(rows,row)) for row in chars]
                    assert min(mass)>=0 and sum(mass)==N*k
                    # Rather than round fractions, use exact rational entries.
                    pooled=scalar([Q(x*N,k) for x in mass])
            assert pooled-adverse==target*p,(n,r,k,target,p,pooled,adverse)
            count+=1
    print(n,count,used)
print("units",used)

