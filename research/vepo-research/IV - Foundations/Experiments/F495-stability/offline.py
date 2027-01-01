from math import comb,prod,log,sqrt
from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def evaluate(m,d,l):
    S=sorted(set(range(2,m+1,2))|set(range(1,d+1)))
    a=F(1,8)
    charge((m+1)*(len(S)+1))
    contrast=[F(0)]+[a**j*prod(F(i-j,i+j) for i in S)/(1+j)**3 for j in range(1,m+1)]
    assert all((not contrast[j])==(j in S) for j in range(1,m+1))
    charge(m+1)
    for j in range(1,m+1):
        if contrast[j]:
            # Bound the attenuation from known even powers.
            assert abs(contrast[j]) <= (a*F(4*j,m))**j
    def panel(r,labels):
        charge((r+1)**2*3)
        v=contrast[:r+1]
        if not labels:
            v=[c if j%2==0 else F(0) for j,c in enumerate(v)]
        energies=sum(comb(r,j)*c*c for j,c in enumerate(v))
        # Coefficients of product (1+z)^k (1-z)^(r-k) via recurrence
        coeff=[(-1)**i*comb(r,i) for i in range(r+1)]
        delta=[]
        for k in range(r+1):
            delta.append(sum(c*t for c,t in zip(coeff,v)))
            nxt=[1]
            for j in range(1,r+1):
                nxt.append(nxt[-1]+coeff[j]+coeff[j-1])
            coeff=nxt
        assert sum(comb(r,j)*t*t for j,t in enumerate(delta))==2**r*energies
        return sum(comb(r,j)*abs(t) for j,t in enumerate(delta))/(2**(r+1))
    assert panel(m,False)==0
    tv=panel(l,True)
    assert (tv==0)==(all(i in S for i in range(1,l+1)))
    print(m,d,l,float(tv))
for m in (8,16,32,64):
    for l in (int(sqrt(m)),m):
        for d in sorted({0,1,l//2,l}): evaluate(m,d,l)
print('charged incl replay',used*2)
