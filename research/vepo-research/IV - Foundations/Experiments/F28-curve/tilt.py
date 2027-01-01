from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import exp, expm1, log, log1p

if not __debug__: raise RuntimeError
used=Counter()


def tick(kind):
    if used.total()>=120000: raise RuntimeError("aggregate")
    used[kind]+=1


blocks=[set((2*i,2*i+1)) for i in range(4)]
pairs=list(combinations(range(8),2))
book=[x|y for x,y in combinations(blocks,2)]
for a,b in pairs:
    tick("pair")
    assert any(a in s and b in s for s in book)
print("pair messages",len(book))
for n in [2,4,8]:
    print("both",n,1-2*Q(n-1,n)**10+Q(n-2,n)**10)
print("block containing first only covers both",Q(4,28))


def dual(L,gamma):
    ell=log(L)
    a=gamma*L
    u0=L-a-6*ell
    lo,hi=1,2*ell
    assert log(lo*u0)>lo and log(hi*u0)<hi
    for _ in range(64):
        tick("root")
        mid=(lo+hi)/2
        if mid<log(mid*u0):
            lo=mid
        else:
            hi=mid
    D=(lo+hi)/2
    # Rescale inequalities by p0; x=a+z, t=p/lambda.
    for z in [-a,-a/2,-10*ell,-2*ell,-ell,-log(D)-1,-log(D)-.0001,-log(D),
              -1,-.1,0,.1,1,ell,10*ell,L]:
        if z < -a: continue
        tick("tangent")
        u=u0+max(0,-z)
        rare=z>=-log(D)
        if rare:
            f=exp(-z)*(D+z+1)
        else:
            logt=-z-log(D)
            f=D*u if logt>80 else D*exp(logt)*log1p(u*exp(-logt))
        tangent=1+D-D*z
        assert f>=tangent-1e-9*max(1,abs(tangent)),(L,gamma,z,f,tangent)
        for y in (0,1,u0/2,u0-1,u0,u-1,u,u+1,L-a,L-a+ell,L-a+2*ell,L,2*L):
            tick("tilt")
            logpen=L-a-2*ell-y
            if rare:
                lhs=0 if logpen>40 else D*u0*exp(-exp(logpen))
            else:
                # For extreme scales the negative exponent is decisive.
                if logpen>40 or logpen+logt>log(u):
                    assert logpen+logt>=log(u)
                    continue
                if logt>80:
                    lhs=D*(u-exp(logpen+logt))
                else:
                    lhs=D*exp(logt)*expm1(log1p(u*exp(-logt))-exp(logpen))
            assert lhs<=D*y+1e-8*max(1,D*y),(L,gamma,z,y,lhs,D*y)
    print("D",L,gamma,round(D,6),"expansion",round(ell+log(ell)+log(1-gamma),6))


for L in (10000,10**6,10**9):
    for g in (.1,.5,.8,.95,.99):
        dual(L,g)
print(used,used.total())

