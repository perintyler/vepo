from itertools import product
from functools import cache
from fractions import Fraction as F
from math import comb
units=0
def tick(n):
    global units
    units+=n
    assert units<=500000
def step(x):
    a=max(0,x.numerator.bit_length()-x.denominator.bit_length())
    if 2**a>x:a-=1
    assert 2**a<=x<2**(a+1)
    return a,a+x/2**a
def prices(x,r):
    out=[F(x)]
    for _ in range(r):
        a,y=step(out[-1])
        if a<100:
            tick(a+4)
            assert y==min(j+out[-1]/2**j for j in range(a+4))
        out.append(y)
    return out
def small(p):
    @cache
    def solve(m,r):
        if not m or not r:return p*m
        best=p*m
        for counts in product(range(6),repeat=m):
            tick(m+1)
            probs=[F(1)]
            for q in counts:
                a=F(1,2**q)
                probs=[x*(1-a)+y*a for x,y in zip(probs+[0],[0]+probs)]
            best=min(best,sum(counts)+sum(v*solve(j,r-1) for j,v in enumerate(probs)))
        return best
    for r,value in enumerate(prices(p,4)):
        assert solve(3,r)==3*value
for p in [2,3,4,7,13,27,32]:small(p)
print('joint DP through three boxes passed')
for a in [8,16,32,128,512,2048]:
    k=2**a
    vals=prices(k,12)
    hi=prices(4*(a+a.bit_length()*2),11)
    lo=prices(F(k,max(2,a*a)),12)
    print(a,tuple(round(float(x),6) for x in vals[1:7]))
    for i in range(2,12):
        assert hi[i-1]>=vals[i]>=lo[i]
        assert (hi[i]-2)*(vals[i]-2)<=(hi[i-1]-2)*(vals[i+1]-2)
print('units',units)
