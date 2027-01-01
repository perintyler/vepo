from itertools import product
from fractions import Fraction as F
# All nonempty choices of nonsingletons, all parity witnesses on their downsets when available.
def moments(v,m,r):
    return tuple(sum(a for x,a in v.items() if x&s==s)
                 for s in range(1<<m) if s.bit_count()<=r)
def check(C,h,m):
    unit=F(1,5*m)
    for s in range(1<<m):
        for i in range(m):
            b=1<<i
            if s&b:continue
            direction=sum(a for x,a in h.items() if x&b and not x&s)
            if direction:break
        else:continue
        break
    else:raise AssertionError
    p={x:unit*F(1,len(C)*16) for x in C}
    for j in range(m):p[1<<j]=unit*(F(3,2) if s>>j&1 else F(1,2))
    p[b]=unit-sum(p[x] for x in C if x!=b and x&b and not x&s)
    p[0]=1-sum(v for x,v in p.items() if x)
    scale=min(p.values())/(2*max(map(abs,h.values())))
    def perturb(z):
        v={x:p[x]+z*scale*h.get(x,0) for x in C}
        assert sum(v.values())==1 and min(v.values())>0
        def cost(t):return unit*t.bit_count()+sum(a for x,a in v.items() if not x&t)
        low=min(map(cost,range(1<<m)))
        optimum=[t for t in range(1<<m) if cost(t)==low]
        assert optimum==[s|b if z*direction>0 else s]
        return v
    return perturb(1),perturb(-1)

units=2*50000+500000
assert units<=750000
for m in (2,3,4):
    C=list(range(1<<m))
    for mask in C[1:]:
        h={i:(-1)**i.bit_count() for i in C if i&mask==i}
        p,q=check(C,h,m)
        r=mask.bit_count()-1
        assert moments(p,m,r)==moments(q,m,r)
        assert moments(p,m,r+1)!=moments(q,m,r+1)
    print(m,len(C)-1)
# One missing singleton. Site 1 always dominates site 2.
for j in range(21):
    for l in range(21-j):
        p={0:F(j,20),1:F(l,20),3:F(20-j-l,20)}
        cost=lambda s:F(s.bit_count(),2)+5*sum(v for x,v in p.items() if not s&x)
        assert cost(int(j<18))==min(map(cost,range(4)))
print("units",units)
