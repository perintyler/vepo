from fractions import Fraction as Q
from itertools import combinations,accumulate
from math import comb,prod,lcm
used=0
def reserve(n):
    global used
    assert used+n<=1500000
    used+=n
for m in range(1,14):
    rates=[]
    for s in range(1,m+1):
        b=m-s+2
        peak=Q(0)
        reserve(comb(m+1,b)*b)
        for X in combinations(range(m+1),b):
            den=[prod(x-y for y in X if x!=y) for x in X]
            norm=lcm(*den)
            mass=[norm//z for z in den]
            assert sum(mass)==0
            if m<=7:
                reserve(b*(b-1))
                assert all(sum(v*x**k for v,x in zip(mass,X))==0 for k in range(b-1))
            y=list(accumulate(mass,initial=0))
            best=Q(2*(max(y)-min(y)),sum(map(abs,mass)))
            peak=max(peak,best)
        if s==1:assert peak==Q(2*comb(m,m//2),1<<m)
        rates.append((m+1)*peak**2/s)
    print(m,float(min(rates)),float(max(rates)))
print("units",used)

