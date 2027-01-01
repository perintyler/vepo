from fractions import Fraction as F
from collections import Counter
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
for d in range(3,10):
    k=d-1
    V=list(range(1,2**d-1))
    X=[tuple((i>>j&1)-(i>>k&1) for j in range(k)) for i in V]
    sign=[(-1)**i.bit_count() for i in V]
    charge(d*len(V))
    errors=[]
    for j in range(d):
        lines=Counter()
        for x,s in zip(X,sign):
            p=x[:j]+x[j+1:] if j<k else tuple(v-x[0] for v in x)
            lines[p]+=s
        errors.append(sum(z!=0 for z in lines.values()))
    assert errors==[int(d%2==0)]*d
    print(d,'bad lines per direction',errors[0])
    if d%2==0:continue
    n=2**k-1
    for r in (4,16,64):
        charge(len(V)*(d+4))
        a=F(r+1,r)
        Z=n+2**(k-2)*(a+1/a-2)
        gap=0
        cols=Counter()
        for x,s in zip(X,sign):
            mass=[F(1,n)]+[a**j/Z for j in x]
            gap+=s*max(mass)/d
            cols[tuple(t-x[0] for t in x)]+=s*mass[1]
        assert sum(cols.values())==0
        local=sum(abs(x) for x in cols.values())*(a*a-a**(-2))
        assert abs(gap)*r>F(1,4*d*n)
        assert local*r*r<=20
    print('scaled at 64',float(abs(gap)*r),float(local*r*r))
print('units including replay',2*units)
