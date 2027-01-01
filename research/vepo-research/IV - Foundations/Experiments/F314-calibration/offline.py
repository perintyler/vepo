from fractions import Fraction as Q
from math import comb,prod
from random import Random
from omissions import calibrate,pilot_order,resolve

used=0
def reserve(c):
    global used
    assert used+c<=2000000
    used+=c
rng=Random(314)
for g in range(256):
    E=tuple(i for i in range(8) if g>>i&1)
    orders=tuple(tuple(rng.sample(range(3),s)) for s in (3,g%4))
    h=16+g%9
    V=tuple(rng.randrange(8) for _ in range(h))
    risk=Q(2+g%7,10)
    delta=Q(1,5)
    reserve(h*2*sum(e.bit_count() for e in E)+(h+1)**2+
            h*sum(len(o)+1 for o in orders)*9)
    sol=calibrate(3,E,orders,V,risk=risk,delta=delta)
    def mass(j):
        return comb(h,j)*risk**j*(1-risk)**(h-j)
    cutoff=max(i for i in range(-1,h+1) if sum(mass(j) for j in range(i+1))<=delta/2)
    assert sol.cutoff==cutoff
    L=[]
    counts=[]
    for order in orders:
        best=bad=0
        for t in range(len(order)+1):
            u=sum(1<<i for i in order[:t])
            num=0
            for x in V:
                options={any(y&e==e for e in E) for y in range(8) if not (y^x)&~u}
                ans=next(iter(options)) if len(options)==1 else None
                assert resolve(3,E,u,x&~u) is ans
                num+=ans is None
            if num<=cutoff or not E or 0 in E:best,bad=t,num
        L.append(best)
        counts.append(bad)
    idx=L.index(max(L))
    assert sol.lengths==tuple(L) and sol.order_index==idx and sol.ambiguous_rows==counts[idx]
    assert sol.omitted==sum(1<<i for i in orders[idx][:L[idx]])==7^sol.required
print("256 families, units",used)
n,h=512,256
reserve(n*(h+2)+2*n*h+4*n+h)
E=tuple(3<<i for i in range(0,n,2))
def sample():
    return sum(1<<i for i in range(n) if rng.randrange(32)==0)
orders=tuple(pilot_order(n,sample(),tuple(rng.sample(range(n),n))) for _ in range(2))
V=tuple(sample() for _ in range(h))
sol=calibrate(n,E,orders,V,risk=Q(1,4))
def actual(u):
    untouched=1
    outside=1
    for e in E:
        j=(u&e).bit_count()
        if j==0: untouched*=1-Q(1,1024)
        if j==1: outside*=Q(31,32)
        if j==2: outside=0
    return untouched*(1-outside)
print("matching",n,tuple(map(len,orders)),sol.lengths,sol.ambiguous_rows,sol.cutoff,float(actual(sol.omitted)))
assert sol.omitted and actual(sol.omitted)<=Q(1,4)
print("units",used)

