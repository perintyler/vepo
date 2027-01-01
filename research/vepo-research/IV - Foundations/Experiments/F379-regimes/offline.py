from fractions import Fraction as F
from math import comb
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
C=[F(1,10),F(1,5),F(2,5),F(11,20),F(3,5),F(2,3),F(3,4)]
for n in (30,60,120,240):
    charge(3*(n+1)**2+len(C)*(n+1))
    B=[int(n*c) for c in C]
    L=[[] for _ in C]
    U=[[] for _ in C]
    for t in range(n+1):
        # Coefficients of (8+2z)^t (1+9z)^(n-t), denominator 10^n
        p=[8**t]
        for j in range(n):
            v=(2*t+72*(n-t)-74*j)*p[j]+18*(n-j+1)*(p[j-1] if j else 0)
            y,r=divmod(v,8*(j+1))
            assert r==0 and y>=0
            p.append(y)
        assert sum(p)==10**n
        assert sum(i*w for i,w in enumerate(p))==(9*n-7*t)*10**(n-1)
        # upper by grouping deficits in pairs, 9/10 per two.
        pref=[0]
        for h in p:pref.append(pref[-1]+h)
        suf=[0]*(n+3)
        for j in reversed(range(n+1)):
            suf[j]=p[j]*10**n+9*(suf[j+2]//10)
        for k,b in enumerate(B):
            L[k].append(pref[b+1])
            U[k].append(pref[b+1]*10**n+9*((suf[b+1]+suf[b+2])//10))
    lo=[0]*len(C)
    hi=lo[:]
    for a in range(n//3+1):
        for b in range(a,(n-a)//2+1):
            charge(len(C))
            c=n-a-b
            for k in range(len(C)):
                lo[k]=max(lo[k],L[k][a]+L[k][b]+L[k][c])
                hi[k]=max(hi[k],U[k][a]+U[k][b]+U[k][c])
    assert all(l*10**n<=h<=3*10**(2*n) for l,h in zip(lo,hi))
    print(n,'lower',[round(l/(3*10**n),4) for l in lo])
    print(n,'upper',[round(h/(3*10**(2*n)),4) for h in hi])
print('units with replay',2*units)
