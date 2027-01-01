from math import isqrt,comb,prod
from fractions import Fraction as F
from functools import cache
from itertools import product
used=0
def reserve(steps):
    global used
    assert used+steps<=85000
    used+=steps
for n in range(4,81,2):
    reserve(n+1)
    m=n//2
    for size in range(1,n):
        assert F(size*comb(n-1-size,m-1),comb(n-1,m))<=F(m,n-1)

def design(n):
    D=n-1
    a,b=F(1,D),F(1,D**2)
    c=F(1,4)
    g=lambda t:t**3+c*t*t
    target=b+c*a
    j=isqrt(n)//8
    while g(F(8*j,n))>=target: reserve(1); j-=1
    def law(t):
        # interpolate fixed variance with a rare negative pattern
        weight=(a-t*t)/(c*c-t*t)
        return {t:1-weight,-c:weight}
    def cubic(t):
        return sum(p*v**3 for v,p in law(t).items())
    while cubic(F(8*j,n))>b: reserve(1); j-=1
    while cubic(F(8*(j+1),n))<=b: reserve(1); j+=1
    lo,hi=F(8*j,n),F(8*(j+1),n)
    # hi alone may have too much variance, so check the final mixture
    weight=(b-cubic(lo))/(cubic(hi)-cubic(lo))
    tdist={lo:(1-weight)*law(lo)[lo],hi:weight*law(hi)[hi]}
    tdist[-c]=1-sum(tdist.values())
    assert min(tdist.values())>=0
    assert sum(p*t*t for t,p in tdist.items())==a
    assert sum(p*t**3 for t,p in tdist.items())==b
    top=F(8*(isqrt(n)//8+1),n)
    w1=F(D-1,D**2)/top**2
    assert 0<=w1<=1
    return [(t,w,p*q) for t,p in tdist.items() for w,q in [(top,w1),(0,1-w1)]]

def patterns(edges):
    if not edges:
        yield ()
        return
    x=edges[0]
    for pat in patterns(edges[1:]):
        yield (x,)+pat
        for i,y in enumerate(pat):
            if x&y==0:
                yield pat[:i]+(x|y,)+pat[i+1:]
keys=set(tuple(sorted(p)) for p in patterns((1,1,2,2,4,4)))
keys.update([(1,1),(1,1,2,2),(3,1,2),(3,3)])
for e in (10,14,20,24,30,40):
    n=2**e
    m=n//2
    reserve(500)
    laws=design(n)
    totals=dict.fromkeys(keys,F(0))
    bound=F(153,n)
    for t,w,prob in laws:
        cells=[n*(1+t*(x*y+y*z+z*x)+w*x*y*z)/8 for x,y,z in product((1,-1),repeat=3)]
        assert min(cells)>=0 and all(u.denominator==1 for u in cells)
        bound+=prob*min(1,18*sum(abs(u/n-F(1,8)) for u in cells)/2)
        @cache
        def injective(pattern):
            reserve(1+len(pattern))
            if not pattern: return 1
            x,*tail=pattern
            value=n*[1,0,t,w][x.bit_count()]*injective(tuple(tail))
            for j,y in enumerate(tail):
                value-=injective(tuple(sorted(tail[:j]+[x^y]+tail[j+1:])))
            return value
        for key in keys:
            totals[key]+=prob*injective(key)/prod(range(n-len(key)+1,n+1))
    for key,v in totals.items():
        assert v==F(-1,n-1)**(sum(x.bit_count() for x in key)//2)
    assert F(7*m*prod(range(m-5,m+1)),prod(range(n-6,n+1)))<F(1,8)
    print(e,'alignment/RMS',float(sum(t*p for t,w,p in laws))*(n-1)**.5,
          'TV upper',float(bound),'certified',bound<F(1,32))
print(len(keys),'patterns',used,'charged')
