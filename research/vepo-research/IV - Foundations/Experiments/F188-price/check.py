from itertools import product,combinations_with_replacement
from math import comb,log2,sqrt
from fractions import Fraction as Q
from functools import cache
# placements up through 24, replacement histograms through 18, selected budgets through 400
assert comb(29,5)+20**4+400*8+128<400000
units=0
def tick(n=1):
    global units
    assert units+n<400000
    units+=n
def costs(a,b,c,d):
    for i,j in [(a,b),(b,a)]:
        A=1+i
        yield A if a*b else A+1+c
        yield 1+A if not d else 2 if c else 2+A
for a,b,c in product(range(2),repeat=3):
    tab=sorted(max(pair) for pair in zip(*(costs(a,b,c,d) for d in range(2))))
    tick()
    if not a*b:assert all(x<=y for x,y in zip(tab,(2,3,3,4)))
    else:assert all(x<=y for x,y in zip(tab,(2,2,4,4)))
    print(a,b,c,tab)
@cache
def tail(n,k):
    if k<0:return 0
    return Q(sum(comb(n,i) for i in range(k+1)),1<<n)
for n in range(1,19):
    for l in range(n//2+1):
        for k in range(n+1):
            tick(l+1)
            v=sum(comb(l,i)*tail(n-2*l,min(n-2*l,k-2*i)) for i in range(l+1))/(1<<l)
            assert 2*v>=tail(n,k)
for t in range(1,25):
    best={}
    for bars in combinations_with_replacement(range(t+1),4):
        tick()
        i,j,k,l=bars
        u,s,r,g,h=i,j-i,k-j,l-k,t-l
        A=s+2*r+3*g+4*h
        if A<t or A>2*t:continue
        val=tail(s+2*(g+h),g+h-u)
        best[A]=max(best.get(A,0),val)
    for A,v in best.items():
        tick()
        assert v==max(tail(2*t-A+3*x,x) for x in range((A-t)//2+1))
print('optimal finite multiplicity bound, leading prediction')
for t in (40,400):
    for A in (t,t*5//4,t*3//2,t*7//4,2*t):
        L=2*t-A
        tick(t)
        v,k=max((tail(L+3*k,k),k) for k in range((A-t)//2+1))
        h=min((A-t)/2,L/sqrt(5))
        p=h/(L+3*h) if h else 0
        e=(L+3*h)*(1+p*log2(p)+(1-p)*log2(1-p)) if p else L
        print(t,A,k,round(h,4),round((log2(v.denominator)-log2(v.numerator))/t,5),round(e/t,5))
print('units',units)
