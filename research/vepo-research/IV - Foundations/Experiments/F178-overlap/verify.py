from fractions import Fraction as F
from itertools import product,combinations
from functools import cache
units=0
def tick(n):
    global units
    units+=n
    assert units<490000
def solve(price,deadline,fn):
    n=len(price)
    @cache
    def value(state,r):
        free=[j for j,x in enumerate(state) if x<0]
        def extend(sub):
            for vals in product((0,1),repeat=len(sub)):
                tick(1)
                out=list(state)
                for j,v in zip(sub,vals):out[j]=v
                yield tuple(out)
        forced=len({fn(x) for x in extend(free)})==1
        if forced or not r:return F(int(forced))
        best=F(0)
        for k in range(1,len(free)+1):
            for sub in combinations(free,k):
                tick(1)
                v=sum(value(st,r-1) for st in extend(sub))
                best=max(best,v*F(1,2**k*10**sum(price[i] for i in sub)))
        return best
    return value((-1,)*n,deadline)
def triangle(x):
    a,b,c,X,Y,T=x
    return (not a and b and X,not b and c and Y,not c and a and T)
def conj(x):return all(x)
for r in (1,2,3):
    g=solve([1]*6,r,triangle)
    p=solve([1]*3,r,conj)
    s=solve([1,1,2],r,conj)
    print(r,'global',g,'local',p,'private doubled',s)
    assert g*g<=s**3<=p**3
words=list(product(range(2),repeat=6))
def count(x):
    c=0
    for sel in combinations(range(6),3):
        tick(64)
        c+=all(triangle(y)==triangle(x) for y in words if all(x[j]==y[j] for j in sel))
    return c
m=min(map(count,words))
assert (F(m,20000))**2>F(1,10**9)
print('fewest certificates',m,'units',units)
