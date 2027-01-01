from collections import Counter
from math import log,log1p,log2,exp,expm1,ceil,floor,sqrt
if not __debug__:raise RuntimeError
ev=Counter(reserve=8000)
def tick(key,n=1):
    if ev.total()+n>190000:raise RuntimeError(ev)
    ev[key]+=n

def g(p,s):
    return p**s*(1+s*(1-p))
worst=0
for i in range(1,201):
    s=i/100
    b=log2(2+s)-s
    c=1/(1-b)
    for j in range(1,201):
        tick("moment")
        p=j/400
        q=1-p
        a,y=g(p,s),g(q,s)
        total=a**c+y**c
        worst=max(worst,total-1)
        assert total<1+2e-12
        r=a**c/total
        assert abs(a*r**b+y*(1-r)**b-total**(1-b))<5e-11
        if i==200 or j==200:assert abs(total-1)<2e-12
print("interpolation",worst<2e-12,flush=True)

c=2/log(3)
critical=(3-c)/(3-.75/log(2))
def value(alpha,t):
    return (1-alpha)*expm1(t)+alpha*log2(1+exp(t))
def slope(alpha,t):
    return (1-alpha)*exp(t)+alpha/log(2)/(1+exp(-t))
def choose(alpha):
    lo,hi=0,log(3)
    for _ in range(80):
        tick("root")
        mid=(lo+hi)/2
        if slope(alpha,mid)*mid<value(alpha,mid):lo=mid
        else:hi=mid
    return hi
print("critical",round(critical,8))
for a in (.0001,.01,.1,.25,.4,.5,.6,critical,.75,.99,1.):
    t=choose(a)
    u=min(a,critical)
    v=value(a,t)/t
    assert abs(v-slope(u,t))<1e-8 and abs(value(u,t)-v*t)<1e-8
    for j in range(1,1001):
        tick("grid")
        h=j*log(3)/1000
        assert value(a,h)/h+1e-10>=v
    print("profile",round(a,7),round(exp(t),7),round(v,7))
print(ev,flush=True)

# Direct cyclic intervals force identical marginal on each available input.
for n in range(2,31):
    for removed in range(1,n):
        counts=Counter()
        for start in range(n):
            tick("interval")
            part={(start+i)%n for i in range(removed)}
            counts.update(part)
        assert all(counts[i]==removed for i in range(n))

# Uniform rank tilted derivative of actual rounded weights.
for L in (10,20,40,80):
    for a in (0.1,0.4,critical):
        n=ceil(exp(L))
        J=L**2
        t=choose(a)
        z=exp(t)
        masses=[ceil(exp(L*(1-i/J)+4*log(L)*i/J)) for i in range(J+1)]
        assert all(x>y for x,y in zip(masses,masses[1:]))
        vals=[(x-y)/x for x,y in zip(masses,masses[1:])]
        tick("weight",len(vals))
        rate=sum(log1p((z-1)*v) for v in vals)/L
        slope0=sum(v*z/(1+v*(z-1)) for v in vals)/L
        assert rate<=z-1 and slope0<=z
        if a==.4:print("rounded",L,round(rate,5),round(z-1,5),round(slope0,5),round(z,5))
print(ev,ev.total())

