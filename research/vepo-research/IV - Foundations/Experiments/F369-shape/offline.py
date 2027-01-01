from itertools import combinations_with_replacement as choose,product
from math import prod
from fractions import Fraction as F
from functools import cache
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def ratio(x):return F(x[1],x[0]) if len(x)>1 else F(0)
def ratios(x):return [F(y,z) for y,z in zip(x[1:],x)]
def concave(x):return ratios(x)==sorted(ratios(x),reverse=True)
@cache
def value(S,Q):
    charge(1)
    if not Q or all(len(x)==1 for x in S):
        return (prod(x[0] for x in S),)*2
    R=max(map(ratio,S))
    optimal=0
    worst=None
    for i,x in enumerate(S):
        if len(x)<2:continue
        T=S[:i]+S[i+1:]
        A=value(T,Q-1)
        B=value(tuple(sorted(T+(x[1:],))),Q-1)
        optimal=max(optimal,x[0]*A[0]+B[0])
        if ratio(x)==R:
            g=x[0]*A[1]+B[1]
            worst=g if worst is None else min(g,worst)
    return optimal,worst
def distort(x):
    D=[F(1)]
    low=F(1)
    for r in ratios(x):
        low=min(low,r)
        D.append(D[-1]*r/low)
    return D
pools=[x[::-1] for n in (2,3,4) for x in choose(range(1,4),n)]
cases=shape=loss=violations=0
for x in pools:
    r=ratios(x)
    for i,(a,b) in enumerate(zip(r,r[1:])):
        if a>=b:continue
        s=(a+b)/2
        V,G=value((x[i:],(s.denominator,s.numerator)),2)
        assert V>G
        violations+=1
for S in choose(pools,2):
    D=list(map(distort,S))
    for Q in range(1,sum(len(x)-1 for x in S)+1):
        V,G=value(S,Q)
        charge(prod(map(len,S)))
        K=max(D[0][i]*D[1][j] for i,j in product(*map(lambda x:range(len(x)),S)) if i+j<=Q)
        assert G<=V<=K*G
        if all(map(concave,S)):
            assert V==G
            shape+=1
        cases+=1
        loss+=V>G
print('cases concave losses forced',cases,shape,loss,violations)
for h in range(1,6):
    S=((5,2,2),)*h+((7,3),)*(2*h)
    V,G=value(S,2*h)
    assert G==5**h*10**(2*h)
    block=7*(5*10+4*7)
    assert V>=block**h>G
    print(h,V,G,block**h)
print('units with replay',2*units)
