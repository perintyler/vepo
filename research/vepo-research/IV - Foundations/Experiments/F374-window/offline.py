from itertools import product
from math import comb,erf,sqrt
from fractions import Fraction as F
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def mass(m,x,y,q):
    hit=x*y
    mixed=x*min(m-y,q+1)+y*min(m-x,q+1)
    both=max(min(m-x,j+1)*min(m-y,q-j+1) for j in range(q+1))
    return hit+mixed+both
charge(8)
assert mass(4,1,1,3)==13 and mass(4,0,2,3)==14

def distribution(m,n,a):
    j,k=divmod(a,n)
    terms=[(j,n-k),(j+1,k)]
    size=sum((m-i-1)*h for i,h in terms)
    charge((size+1)*9)
    # Logarithmic derivative of product of two binomial polynomials.
    l=m-1-j
    P=[0]*(size+1)
    P[0]=j**(n-k)*(j+1)**k
    den=[(0,j*(j+1)),(l,(m-j)*(j+1)),(l-1,j*(m-j-1)),(2*l-1,(m-j)*(m-j-1))]
    num=[(l,den[1][1]*l*(n-k)),(l-1,den[2][1]*(l-1)*k),
         (2*l-1,den[3][1]*(l*(n-k)+(l-1)*k))]
    for i in range(1,size+1):
        w=sum(c*P[i-s] for s,c in num if i>=s)
        w-=sum(c*(i-s)*P[i-s] for s,c in den[1:] if i>=s)
        P[i],r=divmod(w,i*den[0][1])
        assert r==0 and P[i]>=0
    assert sum(P)==m**n
    assert sum(i*p for i,p in enumerate(P))==m**(n-1)*sum((m-x)*(m-x-1)*h for x,h in terms)
    return P
for m,x,var in [(4,F(5,4),F(5,8)),(6,2,2)]:
    for alpha in (-1,0,1):
        slope=F(-3,2)+F(1,2) if m==4 else (-F(4,3) if alpha<0 else -1)
        limit=(1+erf(float(-slope*alpha)/sqrt(2*var)))/2
        for s in (8,16,32):
            n=s*s
            b=int(n*x)
            p=distribution(m,n,b+alpha*s)
            H=sum(p[:b+1])
            rho=F(m-1,m)
            # Bound excess due to guessing by the largest point mass times geometric sum.
            lo=H/m**n
            hi=min(1,(H+(m-1)*max(p))/m**n)
            print(m,alpha,n,round(lo,5),round(hi,5),round(limit,5))
print('units with replay',2*units)
